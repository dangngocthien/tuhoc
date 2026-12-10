from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False, default=1)  # 1-5
    done = db.Column(db.Boolean, nullable=False, default=False)
    absorbed = db.Column(db.Boolean, nullable=False, default=False)  # linh lực của việc này đã được hấp thụ ở trang tu tiên chưa
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    completed_at = db.Column(db.DateTime)


class Character(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.Integer, nullable=False, default=1)  # tầng tính từ 1, xuyên suốt các cảnh giới
    tu_vi = db.Column(db.Integer, nullable=False, default=0)  # tu vi đã tích lũy trong tầng hiện tại
