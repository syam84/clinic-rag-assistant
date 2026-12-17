from pydantic import BaseModel

class LoginTokenResponse(BaseModel):
    refresh_token:str
    access_token:str
    token_type:str

class RefreshTokenRequest(BaseModel):
    refresh_token:str

class RefreshTokenResponse(BaseModel):
    refresh_token:str
    access_token:str
    token_type:str