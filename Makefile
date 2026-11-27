dev:
	uv run uvicorn main:app --app-dir src --reload --host 0.0.0.0 --port 4000

start:
	uv run uvicorn main:app --app-dir src --host 0.0.0.0 --port 4000