from fastapi import FastAPI
from fastapi.concurrency import asynccontextmanager
from app.auth.controller import router as auth_router
from app.database.core import create_db_and_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    create_db_and_tables()
    yield
    # Shutdown code (if needed)

app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)



# @app.get("/users/me/items/")
# async def read_own_items(
#     current_user: Annotated[User, Depends(get_current_active_user)],
# ):
#     return [{"item_id": "Foo", "owner": current_user.username}]