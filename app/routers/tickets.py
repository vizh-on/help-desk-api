from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import Ticket, User
from app.schemas import TicketCreate, TicketUpdate, TicketResponse


router = APIRouter(prefix="/tickets", tags=["Tickets"])


# Создание обращения
@router.post(
    "/",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority,
        owner_id=current_user.id,
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket


# Просмотр обращений
@router.get("/", response_model=list[TicketResponse])
def get_tickets(
    ticket_status: str | None = Query(default=None, alias="status"),
    owner_id: int | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Ticket)

    # Пользователь видит только собственные обращения.
    # Support и Admin видят все обращения.
    if current_user.role == "user":
        query = query.filter(Ticket.owner_id == current_user.id)

    if ticket_status:
        query = query.filter(Ticket.status == ticket_status)

    if owner_id is not None:
        query = query.filter(Ticket.owner_id == owner_id)

    if created_after:
        query = query.filter(Ticket.created_at >= created_after)

    if created_before:
        query = query.filter(Ticket.created_at <= created_before)

    return query.order_by(Ticket.created_at.desc()).all()


# Просмотр конкретного обращения
@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    if current_user.role == "user" and ticket.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access this ticket",
        )

    return ticket


# Изменение обращения сотрудником поддержки или администратором
@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("support", "admin")),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    update_data = ticket_data.model_dump(exclude_unset=True)

    if "assigned_to_id" in update_data:
        assigned_id = update_data["assigned_to_id"]

        if assigned_id is not None:
            assignee = db.query(User).filter(User.id == assigned_id).first()

            if assignee is None or assignee.role not in {"support", "admin"}:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assignee must be a support employee or admin",
                )

    for field, value in update_data.items():
        setattr(ticket, field, value)

    db.commit()
    db.refresh(ticket)

    return ticket


# Удаление обращения
@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    db.delete(ticket)
    db.commit()

    return None