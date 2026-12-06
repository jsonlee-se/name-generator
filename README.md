# Name Generator API

This project provides a simple API for generating names. It includes a general name generator and a Pokémon-themed name generator. Each generator can return a random name, or a name that stays unique for a registered session.

## Files

- `main.py`: Sets up the web endpoints for the name generators.
- `name_generator.py`: Generates a random name by combining an adjective and an animal name.
- `poke_name_gen.py`: Generates a random Pokémon-themed name by combining a nature and a Pokémon name.
- `unique_pool.py`: Tracks registered sessions and the names each session has not used yet.

## API Endpoints

- `GET /names`: Returns a randomly generated name. The same name can be returned again.
- `GET /pokenames`: Returns a randomly generated Pokémon-themed name. The same name can be returned again.
- `POST /register-session`: Creates a session and returns `{"session": "<uuid>"}` with status `201`. Use that id for the unique endpoints. One id works for both generators.
- `GET /unique-names?session=<id>`: Returns an adjective-animal name that this session has not received yet.
- `GET /unique-pokenames?session=<id>`: Returns a nature-Pokémon name that this session has not received yet.
- `DELETE /unique-names?session=<id>`: Clears the unused animal names for that session so the next draw starts from the full list. The session stays registered. Status `204`.
- `DELETE /unique-pokenames?session=<id>`: Clears the unused Pokémon names for that session. The session stays registered. Status `204`.

An unknown session id returns `404`. When every combination for that session has already been issued, the unique endpoint returns `409` until you reset it. Issued names are remembered in memory and are forgotten when the API process restarts.

## License

This project is licensed under the MIT License. For more details, see the [`LICENSE`](LICENSE) file.

## Usage

Start the API, register a session, then request a unique name:

```python
import requests

session = requests.post("http://localhost:8000/register-session").json()["session"]
response = requests.get(
    "http://localhost:8000/unique-names",
    params={"session": session},
)
print(response.json())
```

`GET /names` and `GET /pokenames` do not need a session.
