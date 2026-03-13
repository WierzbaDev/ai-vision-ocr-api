from sqlalchemy.orm import Session

from models.config_app import AppConfig

def set_token_limit(db: Session, key: str, value: int):
    cfg = db.query(AppConfig).filter_by(key=key).first()
    if cfg:
        cfg.value = value
    else:
        cfg = AppConfig(key=key, value=value)
        db.add(cfg)
    db.commit()


def get_token_limit(db: Session, key: str, default: int) -> int:
    cfg = db.query(AppConfig).filter_by(key=key).first()
    return cfg.value if cfg else default