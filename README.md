# TODO app: solution notes

A TODO list on the provided Docker setup. React (hooks only) talks to a Django API, and all data lives in MongoDB (no Django models, serializers or SQLite).

```
React (:3000)  --GET/POST /todos-->  Django (:8000)  -->  MongoDB (:27017)
```

- `GET /todos` returns the todos, newest first. `POST /todos` with `{"description": "..."}` creates one and returns `201`. Both `/todos` and `/todos/` work.
- Errors are JSON: `400` invalid input, `413` body too large, `415` not JSON, `503` database unavailable, `500` anything else. Database details go to the server log, never to the client.
- After a todo is created the UI fetches the list again, so the page always shows what MongoDB holds.

## Design

Each layer depends only on the one below it, and only through a small interface.

```
TodoListView (HTTP)  ->  TodoService (rules)  ->  TodoRepository (interface)  <-  MongoTodoRepository
```

| Principle | Where |
| --- | --- |
| Single responsibility | `views.py` handles HTTP, `validators.py` checks the request shape, `services.py` holds the rules, `repository.py` is the only code that touches MongoDB, `config.py` reads settings. |
| Open/closed | A new storage (Postgres, in memory) is a new `TodoRepository` class. The service and the view do not change. |
| Liskov substitution | `FakeTodoRepository` in the tests replaces `MongoTodoRepository` without the service noticing. |
| Interface segregation | `TodoRepository` has two methods, only what the service needs. |
| Dependency inversion and injection | The service gets a `TodoRepository`, the view gets a service (`as_view(service=...)`). `views.py` is the only place that wires real objects together. |
| Errors at the boundary | The repository turns `PyMongoError` into `StorageError`, so nothing above it knows which database is used. `handle_exception` in the view maps errors to responses in one place. |
| Config over constants | `config.py` and `config.js` read environment variables with defaults and validate them at start-up. |

The React side follows the same idea: `api/` (HTTP), `hooks/useTodos` (state and actions), `components/` (UI only). The hook takes the API as an argument, so tests pass a fake one.

## Layout

```
src/rest/rest/
  config.py       settings from environment variables
  errors.py       ValidationError, StorageError
  entities.py     Todo
  validators.py   request shape checks
  services.py     TodoService
  repository.py   TodoRepository interface, MongoTodoRepository
  views.py        TodoListView and the wiring
  tests/          unit and view tests
src/app/src/
  config.js       REACT_APP_* settings
  api/            fetch client and todo calls
  hooks/          useTodos
  components/     TodoForm, TodoList
  App.test.js, api/client.test.js
```

## Run

You need Docker (Docker Desktop on Mac or Windows) and Git. The commands below work on Mac, Linux and Windows. Only the way to set an environment variable differs, so pick your shell.

1. Set the code path. Run this inside the cloned folder.

| Shell | Command |
| --- | --- |
| Mac, Linux, Git Bash, WSL | `export ADBREW_CODEBASE_PATH="$(pwd)/src"` |
| Windows PowerShell | `$env:ADBREW_CODEBASE_PATH = "$(Get-Location)\src"` |
| Windows cmd | `set ADBREW_CODEBASE_PATH=%cd%\src` |

2. Build and start (these are the same in every shell):

```
docker-compose build
docker-compose up -d
docker ps
curl localhost:8000/todos
```

`docker ps` should list `api`, `app` and `mongo`. In Windows PowerShell, use `curl.exe` instead of `curl`. `docker compose` (with a space) works the same as `docker-compose`.

3. Open http://localhost:3000. The first start of `app` takes a few minutes while it downloads the packages.

ARM computers (Apple Silicon Macs, Windows on ARM): MongoDB 4.4 is only packaged for amd64, so also set `DOCKER_DEFAULT_PLATFORM=linux/amd64` the same way as the variable above, before `docker-compose build`.

Tests (same in every shell):

```
docker exec -it api bash -c "cd /src/rest && python manage.py test"
docker exec -it app bash -c "cd /src/app && CI=true yarn test"
```

Stop everything with `docker-compose down`.

## Configuration

Everything has a default. To change a value, add it under `environment:` of the service in `docker-compose.yml`.

| API variable | Default | Meaning |
| --- | --- | --- |
| `MAX_DESCRIPTION_LENGTH` | `500` | Longest todo text |
| `MAX_BODY_BYTES` | `10000` | Largest request body |
| `TODOS_COLLECTION` | `todos` | Mongo collection |
| `LIST_SORT_FIELD`, `LIST_SORT_DESC` | `_id`, `true` | List order |
| `LIST_LIMIT` | `100` | Most todos returned |

| App variable | Default |
| --- | --- |
| `REACT_APP_API_BASE_URL` | `http://localhost:8000` |
| `REACT_APP_TODOS_PATH` | `/todos/` |
| `REACT_APP_MAX_DESCRIPTION_LENGTH` | `500` |
| `REACT_APP_REQUEST_TIMEOUT_MS` | `8000` |

## How the Docker setup works

- **One image, three containers.** The `Dockerfile` builds a single image with Python 3.8, the packages from `requirements.txt`, Node with Yarn, and MongoDB 4.4. `docker-compose.yml` starts it three times, each with its own `command`: Django `runserver` for `api`, `yarn install && yarn start` for `app`, and `mongod` for `mongo`.
- **The code is mounted, not copied.** `${ADBREW_CODEBASE_PATH}:/src` is a bind mount, so edits on your computer show up in the containers at once and Django and React reload without a rebuild. Only a change to `Dockerfile` or `requirements.txt` needs `docker-compose build`.
- **Ports.** `8000` (API), `3000` (React) and `27017` (Mongo) are published to your computer.
- **How the API finds Mongo.** The `Dockerfile` sets `MONGO_HOST=mongo` and `MONGO_PORT=27017`, and `views.py` builds the connection string from them. `mongo` is the service name, which Docker resolves to that container.
- **Where data lives.** Mongo writes to `/data/db`, mounted from `${ADBREW_CODEBASE_PATH}/db`, so todos survive `docker-compose down`. That folder is in `.gitignore`.
- **Changes made to the Dockerfile.** The original no longer builds. `python:3.8` now points to Debian 12, which has no `libssl1.1` (MongoDB 4.4 needs it), so the base image is pinned to `python:3.8-bullseye`. Debian 11's security repository has been removed, so that line is dropped from `sources.list`. `easy_install pip` is removed because `pip` already ships with the image.
- **For production** you would use separate images (the official `mongo` image, a built React bundle), a real WSGI server instead of `runserver`, and managed storage. The single shared image is simple, but heavy.

---

# NOTE: DO NOT FORK THIS REPOSITORY. CLONE AND SETUP A STANDALONE REPOSITORY.

# Adbrew Test!

Hello! This test is designed to specifically test your Python, React and web development skills. The task is unconventional and has a slightly contrived setup on purpose and requires you to learn basic concepts of Docker on the fly. 


# Structure

This repository includes code for a Docker setup with 3 containers:
* App: This is the React dev server and runs on http://localhost:3000. The code for this resides in src/app directory.
* API: This is the backend container that run a Django instance on http://localhost:8000. 
* Mongo: This is a DB instance running on port 27017. Django views already have code written to connect to this instance of Mongo.

We highly recommend you go through the setup in `Dockerfile` and `docker-compose.yml`. If you are able to understand and explain the setup, that will be a huge differentiator.

# Setup
1. Clone this repository (DO NOT FORK)
```
git clone https://github.com/adbrew/test.git
```
2. Change into the cloned directory and set the environment variable for the code path. Replace `path_to_repository` appropriately.
```
export ADBREW_CODEBASE_PATH="{path_to_repository}/test/src"
```
3. Build container (you only need to build containers for the first time or if you change image definition, i.e., `Dockerfile`). This step will take a good amount of time.
```
docker-compose build
```
4. Once the build is completed, start the containers:
```
docker-compose up -d
```
5. Once complete, `docker ps` should output something like this:
```
CONTAINER ID   IMAGE               COMMAND                  CREATED         STATUS         PORTS                      NAMES
e445be7efa61   adbrew_test_api     "bash -c 'cd /src/re…"   3 minutes ago   Up 2 seconds   0.0.0.0:8000->8000/tcp     api
0fd203f12d8a   adbrew_test_app     "bash -c 'cd /src/ap…"   4 minutes ago   Up 3 minutes   0.0.0.0:3000->3000/tcp     app
884cb9296791   adbrew_test_mongo   "/usr/bin/mongod --b…"   4 minutes ago   Up 3 minutes   0.0.0.0:27017->27017/tcp   mongo
```
6. Check that you are able to access http://localhost:3000 and http://localhost:8000/todos
7. If the containers in #5 or #6 are not up, we would like you to use your debugging skills to figure out the issue. Only reach out to us if you've exhausted all possible options. The `app` container may take a good amount of time to start since it will download all package dependencies.

# Tips
1. Once containers are up and running, you can view container logs by executing `docker logs -f --tail=100 {container_name}` Replace `container_name` with `app` or `api`(output of `docker ps`)
2. You can enter the container and inspect it by executing `docker exec -it {container_name} bash` Replace `{container_name}` with `app` or `api` (output of `docker ps`)
3. Shut all containers using `docker-compose down`
4. Restart a container using `docker restart {container_name}`


# Task

When you run `localhost:3000`, you would see 2 things:
1. A form with a TODO description textbox and a submit button. On this form submission, the app should interact with the Django backend (`POST http://localhost:8000/todos`) and create a TODO in MongoDB.
2. A list with hardcoded TODOs. This should be changed to reflect TODOs in the backend (`GET http://localhost:8000/todos`). 
3. When the form is submitted, the TODO list should refresh again and fetch latest list of TODOs from MongoDB.

# Instructions [IMPORTANT] 
1. All React code should be implemented using [React hooks](https://reactjs.org/docs/hooks-intro.html) and should not use traditional stateful React components and component lifecycle method.
2. Do not use Django's model, serializers or SQLite DB. Persist and retrieve all data from the mongo instance. A `db` instance is already present in `views.py`.
3. Do not bypass the Docker setup. Submissions that do not have proper docker setup will be rejected.
4. We are looking for developers who have strong fundamentals and can ramp up fast. We expect you to learn and grasp basic React Hooks/Mongo/Docker concepts on the fly.
5. Do not fork this repository or submit your solution as a PR since this is a public repo and there are other candidates taking the same test. Send us a link to your repo privately.
6. If you are able to complete the test, we will have a live walkthrough of your code and ask questions to check your understanding.
7. The code for the actual solution is pretty easy. The code quality in your solution should be production-ready - error handling, abstractions, well-maintainable and modular code. If you're not aware, we recommend reading a bit about software design principles and applying them (both JS and Python). Here are some reading resources to get you started:
   * https://kinsta.com/blog/python-object-oriented-programming/
   * https://realpython.com/solid-principles-python/
   * https://www.toptal.com/python/python-design-patterns