"""
用户模型
迁移自 wgx/backend/models.py - AdminUser 和 RegularUser
100% 保留原 Django 模型的所有字段、类型、约束、关系
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Date, Boolean, ForeignKey, func, BigInteger
)
from sqlalchemy.orm import relationship
from database import Base


class AdminUser(Base):
    """
    超级管理员/政府/施工企业/运维人员账户模型
    原 Django 模型: backend.AdminUser (AUTH_USER_MODEL)
    表名保留: admin_user
    """
    __tablename__ = "admin_user"

    # 原 Django 字段映射
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="用户ID")
    password = Column(String(128), nullable=False, comment="密码哈希 (Django PBKDF2)")
    last_login = Column(DateTime, nullable=True, comment="最后登录时间")
    is_superuser = Column(Boolean, default=False, comment="是否为超级管理员")
    username = Column(String(150), unique=True, nullable=False, comment="用户名")
    first_name = Column(String(150), default="", comment="名")
    last_name = Column(String(150), default="", comment="姓")
    email = Column(String(254), default="", comment="邮箱")
    is_staff = Column(Boolean, default=False, comment="是否为内部员工")
    is_active = Column(Boolean, default=True, comment="是否激活")
    date_joined = Column(DateTime, default=func.now(), comment="注册日期")

    # 自定义字段 (原 backend/models.py 自定义字段)
    ROLE_CHOICES = (
        ('admin', '超级管理员'),
        ('government', '政府人员'),
        ('company', '施工企业'),
        ('operation', '运维人员'),
    )
    role = Column(String(20), default='government', comment="角色类型: admin/government/company/operation")
    phone = Column(String(11), default="", comment="联系电话")
    department = Column(String(100), default="", comment="所属部门/单位")
    avatar = Column(String(100), default="", comment="头像路径")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")

    # 关系定义
    # 对应原 Django related_name 的反向关系

    @property
    def is_authenticated(self):
        return True

    def __repr__(self):
        return f"<AdminUser {self.username} ({self.role})>"


class RegularUser(Base):
    """
    普通居民用户模型
    原 Django 模型: backend.RegularUser (NOT AbstractUser)
    表名保留: regular_user
    字段严格对齐原 Django 实际字段: id/username/password/phone/address/community_id/avatar/created_at/last_login
    """
    __tablename__ = "regular_user"

    # 原 Django RegularUser 实际字段（非 AbstractUser，无 first_name/last_name/email 等）
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="用户ID")
    username = Column(String(150), unique=True, nullable=False, comment="用户名")
    password = Column(String(128), nullable=False, comment="密码哈希")
    phone = Column(String(20), default="", comment="联系电话")
    address = Column(String(200), default="", comment="居住地址")
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="SET NULL"), nullable=True, comment="所属小区ID")
    avatar = Column(String(200), default="", comment="头像路径")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    last_login = Column(DateTime, nullable=True, comment="最后登录时间")

    # 关系
    community = relationship("Community", backref="residents", foreign_keys=[community_id])

    @property
    def is_active(self):
        """原 Django RegularUser.is_active 属性 - 始终为 True"""
        return True

    def __repr__(self):
        return f"<RegularUser {self.username}>"
