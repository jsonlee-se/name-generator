from fastapi import FastAPI, HTTPException, Query, Response

import name_generator as ng
import poke_name_gen as png
from unique_pool import PoolExhausted, UnknownSession, animal_pool, pokemon_pool, registry

app = FastAPI()


@app.get("/names")
def get_name():
    return {"name": ng.generate_name()}


@app.get("/pokenames")
def get_pokemon_name():
    return {"name": png.generate_name()}


@app.post("/register-session", status_code=201)
def register_session():
    return {"session": registry.register()}


@app.get("/unique-names")
def get_unique_name(session: str = Query(...)):
    return _draw(animal_pool, session)


@app.get("/unique-pokenames")
def get_unique_pokemon_name(session: str = Query(...)):
    return _draw(pokemon_pool, session)


@app.delete("/unique-names", status_code=204)
def reset_unique_names(session: str = Query(...)):
    _reset(animal_pool, session)
    return Response(status_code=204)


@app.delete("/unique-pokenames", status_code=204)
def reset_unique_pokemon_names(session: str = Query(...)):
    _reset(pokemon_pool, session)
    return Response(status_code=204)


def _draw(pool, session: str):
    try:
        return {"name": pool.draw(session)}
    except UnknownSession:
        raise HTTPException(status_code=404, detail="Session not found")
    except PoolExhausted:
        raise HTTPException(status_code=409, detail="No unused names left for this session")


def _reset(pool, session: str) -> None:
    try:
        pool.reset(session)
    except UnknownSession:
        raise HTTPException(status_code=404, detail="Session not found")
