from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.core.database import Base

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True) # Clerk user ID
    session_id = Column(String, index=True)
    role = Column(String) # 'user' or 'assistant'
    content = Column(Text)
    sources = Column(Text, nullable=True) # JSON string of sources
    created_at = Column(DateTime, default=datetime.utcnow)
    
    

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    filename = Column(String) 
    file_url = Column(String) 
    storage_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

