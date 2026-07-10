from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.profile import Profile
from app.repositories.profile_repository import ProfileRepository
from app.schemas.user import ProfileCreate, ProfileUpdate


class ProfileService:
    def __init__(self, db: Session):
        self.repository = ProfileRepository(db)

    def create_profile(self, user_id: int, schema: ProfileCreate) -> Profile:
        existing_profile = self.repository.get_by_user_id(user_id)

        if existing_profile is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already has a profile",
            )

        profile = Profile(
            user_id=user_id,
            full_name=schema.full_name,
            bio=schema.bio,
        )

        return self.repository.create(profile)

    def get_profiles(self) -> list[Profile]:
        return self.repository.get_all()

    def get_my_profile(self, user_id: int) -> Profile:
        profile = self.repository.get_by_user_id(user_id)

        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )

        return profile

    def get_profile(self, profile_id: int) -> Profile:
        profile = self.repository.get_by_id(profile_id)

        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )

        return profile

    def update_my_profile(self, user_id: int, schema: ProfileUpdate) -> Profile:
        profile = self.get_my_profile(user_id)

        return self.update_profile(profile.id, schema)

    def update_profile(self, profile_id: int, schema: ProfileUpdate) -> Profile:
        update_fields = schema.model_fields_set

        if not update_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided",
            )

        if "full_name" in update_fields and schema.full_name is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="full_name cannot be null",
            )

        profile = self.get_profile(profile_id)

        if "full_name" in update_fields:
            profile.full_name = schema.full_name

        if "bio" in update_fields:
            profile.bio = schema.bio

        return self.repository.update(profile)

    def delete_my_profile(self, user_id: int) -> None:
        profile = self.get_my_profile(user_id)

        self.repository.delete(profile)

    def delete_profile(self, profile_id: int) -> None:
        profile = self.get_profile(profile_id)

        self.repository.delete(profile)
