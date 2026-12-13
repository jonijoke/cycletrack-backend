from fastapi import FastAPI

from controllers import bikes_controller, rides_controller, users_controller

app = FastAPI()

app.include_router(users_controller.router)
app.include_router(bikes_controller.router)
app.include_router(rides_controller.router)