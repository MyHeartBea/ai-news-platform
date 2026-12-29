from passlib.context import CryptContext

#创建加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hash_password(password:str):
    return pwd_context.hash(password)


def varify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

