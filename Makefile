## ----------------------------------------------------------------------
## Utility commands to run sql database migrations using flask-migrate
## ----------------------------------------------------------------------

SEED_FILES	:= $(shell find . -type f -name "*.sql" -not -path "tmp/*" -not -path "*.venv*")
NAME	 	?= $(shell git -C . config remote.origin.url | rev | cut -d '/' -f 1 | rev | sed 's/\.git//g' | sed 's/\.sql//g')

.PHONY: help
help:	## Show this help
	@sed -ne '/@sed/!s/## //p' $(MAKEFILE_LIST)

.PHONY: bootstrap
bootstrap:	## Bootstrap this repository.
		## Usage: make boostrap NAME=test 
		## This will create a db with username: test and dbname: test
	@sed 's/boilerplate/$(NAME)/g' .env.example > .env
	@sed 's/boilerplate/$(NAME)/g' docker-compose.yml.example > docker-compose.yml

.PHONY: shell/start
shell/start:	## Start a pipenv shell
	@echo ">> Starting pipenv shell"
	@PIPENV_VENV_IN_PROJECT=1 pipenv shell --python 3.10

.PHONY: shell/stop
shell/stop:	## Stop a pipenv shell
	@echo ">> Exiting from pipenv shell"
	@exit

.PHONY: install
install:	## Install all dependencies
	@pipenv install --dev

.PHONY: migrate
migrate:	## Generate a migration file using optional message passed in MESSAGE
		## Usage: make migrate [MESSAGE="add totp tables"]
		## This will create a migration file with name: 0001_{alembic_version}_add_totp_tables.py
		## The index is the highest existing index + 1, padded to 4 digits
	@./migrate.sh "$(MESSAGE)"

.PHONY: upgrade
upgrade:	## Run all migrations
	@flask db upgrade	

.PHONY: db/seed
db/seed:	## Seed the db with .sql files inside ./seed directory. 
	@for file in $(SEED_FILES) ; do \
		echo ">> Seeding file $$file"; \
    	mysql -h 127.0.0.1 -P 3306 -u $(NAME) -p'password' $(NAME) < $$file ; \
    done

.PHONY: db/start
db/start:	## Start a local mysql container
	@echo ">> Starting db"
	@docker-compose -f docker-compose.yml up -d

.PHONY: db/stop
db/stop:	## Stop a local mysql container
	@echo ">> Stopping db"
	@docker-compose -f docker-compose.yml down

.PHONY: lint
lint:	## Run lint
	@echo ">> Running lint"
	@pylint app/

.PHONY: fmt
fmt:	## Run fmt
	@echo ">> Running fmt"
	@black .

.PHONY: docker/build
docker/build:
	docker build -t migration_services .

.PHONY: docker/shell
docker/shell: docker/build
	docker run -v ".:/app/" --env-file ./.env -it migration_services /bin/bash
