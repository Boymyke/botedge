import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from db.engine import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    system_prompt = Column(Text, nullable=False, default="You are a helpful AI phone assistant.")
    voice_name = Column(String(50), nullable=False, default="Charon")
    greeting = Column(Text, default="Hello! How can I help you today?")
    language = Column(String(10), default="en-US")
    tools_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    phone_numbers = relationship("PhoneNumber", back_populates="agent")
    call_logs = relationship("CallLog", back_populates="agent")
    documents = relationship("Document", back_populates="agent")
    campaigns = relationship("Campaign", back_populates="agent")


class PhoneNumber(Base):
    __tablename__ = "phone_numbers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    number = Column(String(20), nullable=False, unique=True)
    friendly_name = Column(String(100), default="")
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    call_type = Column(String(20), default="inbound")
    webhook_url = Column(String(500), default="")
    is_active = Column(Boolean, default=True)
    sid = Column(String(50), default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    agent = relationship("Agent", back_populates="phone_numbers")


class CallLog(Base):
    __tablename__ = "call_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    call_sid = Column(String(50), nullable=False, unique=True)
    phone_number = Column(String(20), default="")
    caller_number = Column(String(20), default="")
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    direction = Column(String(10), default="inbound")
    status = Column(String(20), default="completed")
    duration = Column(Integer, default=0)
    channel = Column(String(20), default="twilio")
    recording_url = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    agent = relationship("Agent", back_populates="call_logs")
    transcripts = relationship("Transcript", back_populates="call_log", cascade="all, delete-orphan")


class Transcript(Base):
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(Integer, ForeignKey("call_logs.id"), nullable=False)
    speaker = Column(String(20), default="user")
    text = Column(Text, default="")
    timestamp = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    call_log = relationship("CallLog", back_populates="transcripts")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), default="")
    file_type = Column(String(10), default="pdf")
    file_size = Column(Integer, default=0)
    status = Column(String(20), default="processing")
    chunk_count = Column(Integer, default=0)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

    agent = relationship("Agent", back_populates="documents")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    status = Column(String(20), default="draft")
    total_contacts = Column(Integer, default=0)
    dialed_contacts = Column(Integer, default=0)
    answered_contacts = Column(Integer, default=0)
    csv_filename = Column(String(255), default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    launched_at = Column(DateTime, nullable=True)

    agent = relationship("Agent", back_populates="campaigns")
    contacts = relationship("CampaignContact", back_populates="campaign", cascade="all, delete-orphan")


class CampaignContact(Base):
    __tablename__ = "campaign_contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    name = Column(String(100), default="")
    phone = Column(String(20), nullable=False)
    custom_field_1 = Column(String(255), default="")
    custom_field_2 = Column(String(255), default="")
    status = Column(String(20), default="pending")
    call_sid = Column(String(50), default="")
    called_at = Column(DateTime, nullable=True)

    campaign = relationship("Campaign", back_populates="contacts")


class Approval(Base):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    call_sid = Column(String(50), default="")
    action_type = Column(String(50), default="transfer")
    reason = Column(Text, default="")
    transfer_to = Column(String(20), default="")
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)


class Tool(Base):
    __tablename__ = "tools"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, default="")
    tool_type = Column(String(20), default="function")
    is_enabled = Column(Boolean, default=True)
    config_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), default="Admin")
    email = Column(String(200), default="")
    company = Column(String(200), default="")
    timezone = Column(String(50), default="UTC")
    avatar_url = Column(String(500), default="")
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)
    date = Column(String(10), nullable=False)
    time = Column(String(5), nullable=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

