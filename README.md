## boilerplate.sql

Run sql database migrations.

## Getting Started

### Prerequisites

- **[Docker](https://www.docker.com/)**
- **[Python 3.10](https://www.python.org/downloads/release/python-3100/)**
- **[Pipenv](https://pypi.org/project/pipenv/)**

### Setup

1. Run `make help` to get a list of all available commands.

2. Run `make bootstrap` to bootstrap this repository once. Commit the results of the bootstrap. This is a one time setup activity only

3. Run the following to install dependencies:
```sh
$ make shell/start
$ make install
```

4. Start your local instance of database using `make db/start`.


### Migrations

1. Run the following command in the root of the repository to create a migration against your local database:
```sh
$ make shell/start
$ make migrate MESSAGE="add totp tables"
```
This creates `migrations/versions/0001_{alembic_version}_add_totp_tables.py`. The index is the highest existing index + 1, padded to 4 digits.

2. Run the following command in the root of the repository to run migrations against your local database:
```sh
$ make shell/start
$ make upgrade
```

3. Any other sql related commands can be put in `extra` which need to be run. Make sure they are idempotent.

### Best Practices

1. Make your changes inside the `app/models` directory only.

2. Remember to use full imports and not relative ones.

3.  Create a separate `ForeignKeyConstraint` in `__table_args__` instead of creating it in the column. This will help flask-migrate avoid unnecessary column drop queries when you just want to frop a foreign key constraint from a column.


### Things to remember

1. Run `make shell/start` before you run any other make commands

2. Always run fmt on the repository:
```sh
$ make shell/start
$ make fmt
```
