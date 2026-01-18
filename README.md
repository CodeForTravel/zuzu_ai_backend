

Generate a new migration file
alembic revision --autogenerate -m "short description of what you changed"


Always check the generated file
ls -lt alembic/versions/ | head -1          # see newest file
cat alembic/versions/THAT_FILE.py           # look inside

Apply the migration
alembic upgrade head
