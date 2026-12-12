from fastapi import FastAPI

from controllers import users_controller, bikes_controller


app = FastAPI()

app.include_router(users_controller.router)
app.include_router(bikes_controller.router)