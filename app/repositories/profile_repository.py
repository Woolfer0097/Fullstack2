from sqlalchemy.orm import Session

from app.models.profile import Profile


class ProfileRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, profile: Profile) -> Profile:
        return self._save(profile)

    def get_all(self) -> list[Profile]:
        return self.db.query(Profile).all()

    def get_by_id(self, profile_id: int) -> Profile | None:
        return self.db.query(Profile).filter(Profile.id == profile_id).first()

    def get_by_user_id(self, user_id: int) -> Profile | None:
        return self.db.query(Profile).filter(Profile.user_id == user_id).first()

    def update(self, profile: Profile) -> Profile:
        return self._save(profile)

    def delete(self, profile: Profile) -> None:
        self.db.delete(profile)
        self.db.commit()

    def _save(self, profile: Profile) -> Profile:
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)

        return profile
