import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.deps import get_current_admin_user, get_db
from api.db.models import User, XAccount
from api.schemas.account import XAccountCreate, XAccountResponse, XAccountUpdate

logger = structlog.get_logger()

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("", response_model=list[XAccountResponse])
async def list_accounts(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user),
) -> list[XAccountResponse]:
    result = await db.execute(select(XAccount).order_by(XAccount.id))
    return list(result.scalars().all())


@router.post("", response_model=XAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    payload: XAccountCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user),
) -> XAccountResponse:
    existing = await db.execute(
        select(XAccount).where(XAccount.username == payload.username)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Account '{payload.username}' already exists",
        )
    account = XAccount(**payload.model_dump())
    db.add(account)
    await db.commit()
    await db.refresh(account)
    logger.info("account_created", username=account.username)
    return account


@router.get("/{account_id}", response_model=XAccountResponse)
async def get_account(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user),
) -> XAccountResponse:
    result = await db.execute(select(XAccount).where(XAccount.id == account_id))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account


@router.patch("/{account_id}", response_model=XAccountResponse)
async def update_account(
    account_id: int,
    payload: XAccountUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user),
) -> XAccountResponse:
    result = await db.execute(select(XAccount).where(XAccount.id == account_id))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(account, field, value)
    await db.commit()
    await db.refresh(account)
    return account


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user),
) -> None:
    result = await db.execute(select(XAccount).where(XAccount.id == account_id))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    await db.delete(account)
    await db.commit()
    logger.info("account_deleted", account_id=account_id)
