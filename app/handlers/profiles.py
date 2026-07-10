from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_role
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import ProfileCreate, ProfileResponse, ProfileUpdate
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/profiles", tags=["profiles"])


def get_profile_service(db: Session = Depends(get_db)) -> ProfileService:
    return ProfileService(db)


@router.post("/me", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    schema: ProfileCreate,
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
):
    return service.create_profile(current_user.id, schema)


@router.get("/me", response_model=ProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
):
    return service.get_my_profile(current_user.id)


@router.patch("/me", response_model=ProfileResponse)
def update_my_profile(
    schema: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
):
    return service.update_my_profile(current_user.id, schema)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_profile(
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> None:
    service.delete_my_profile(current_user.id)


@router.get("/", response_model=list[ProfileResponse])
def get_profiles(
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    service: ProfileService = Depends(get_profile_service),
):
    return service.get_profiles()


@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(
    profile_id: int,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    service: ProfileService = Depends(get_profile_service),
):
    return service.get_profile(profile_id)


@router.patch("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: int,
    schema: ProfileUpdate,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    service: ProfileService = Depends(get_profile_service),
):
    return service.update_profile(profile_id, schema)


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(
    profile_id: int,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    service: ProfileService = Depends(get_profile_service),
) -> None:
    service.delete_profile(profile_id)
