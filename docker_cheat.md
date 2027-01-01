# Docker Cheatsheet

A general guide to what Docker is, when to use it, and the steps for using it in any project.

## Contents

1. [What is Docker?](#1-what-is-docker)
2. [Why and when to use it](#2-why-and-when-to-use-it)
3. [Key words](#3-key-words)
4. [Starting Docker](#4-starting-docker)
5. [Running an existing image](#5-running-an-existing-image)
6. [Packaging your own app: the Dockerfile](#6-packaging-your-own-app-the-dockerfile)
7. [Running several things together: Compose](#7-running-several-things-together-compose)
8. [Ports, volumes and environment variables](#8-ports-volumes-and-environment-variables)
9. [Steps for any project](#9-steps-for-any-project)
10. [Command reference](#10-command-reference)
11. [Cleaning up](#11-cleaning-up)
12. [Common problems](#12-common-problems)

---

## 1. What is Docker?

Docker runs software in **containers**. A container is an isolated process that comes with everything the software needs: the program, its libraries and its settings. It runs the same way on any machine that has Docker.

A container is **not** a full virtual machine. A virtual machine runs its own complete operating system. Containers share the kernel (the core) of the system they run on, so they are smaller and start faster.

---

## 2. Why and when to use it

**It solves:**

- **"It works on my machine."** Everyone runs the same versions with the same setup.
- **Long install instructions.** One command can replace a page of steps.
- **Clashing versions.** Two projects can use different versions of PostgreSQL side by side.
- **Messy machines.** Delete the container and the software is gone.
- **Deployment.** What you tested is what runs on the server.

**Use it when:**

- Your project needs a service such as a database
- Other people need to run your project
- You are deploying an app or an API

**You probably don't need it when:**

- It is a single script or notebook with a few Python packages. A virtual environment is enough.
- You would only be adding it to say that you used it

A common middle ground is to run the **database in Docker** and your **code normally** on your machine.

---

## 3. Key words

| Word | Meaning |
|---|---|
| **Image** | A read-only package containing the software and its setup. Like a recipe. |
| **Container** | A running (or stopped) instance of an image. Like the meal made from the recipe. |
| **Dockerfile** | A text file with the instructions for building your own image. |
| **Registry** | A place to download images from. The default is [Docker Hub](https://hub.docker.com). |
| **Tag** | The version of an image. In `postgres:17`, the tag is `17`. |
| **Volume** | Storage managed by Docker that survives when a container is deleted. |
| **Port mapping** | Connects a port on your computer to a port inside a container. |
| **Compose** | A tool that runs one or more containers from a single YAML file. |

How they fit together:

```text
Dockerfile --build--> Image --run--> Container
```

---

## 4. Starting Docker

Docker has to be running in the background before any command works.

| Setup | Command |
|---|---|
| Docker Desktop on Linux | `systemctl --user start docker-desktop` |
| Docker Engine on Linux | `sudo systemctl start docker` |
| Docker Desktop on Mac or Windows | Open the app |

Check that it works:

```bash
docker run --rm hello-world
```

This downloads a tiny test image, runs it, and prints a message.

---

## 5. Running an existing image

Most common software already has an image, so often you don't build anything.

```bash
docker run -d --name my-db -e POSTGRES_PASSWORD=secret -p 5433:5432 postgres:17
```

| Part | What it does |
|---|---|
| `docker run` | Creates and starts a container. Downloads the image if you don't have it. |
| `-d` | Detached: runs in the background |
| `--name my-db` | Gives the container a name you can use in other commands |
| `-e NAME=value` | Sets an environment variable inside the container |
| `-p 5433:5432` | Connects port 5433 on your computer to 5432 in the container |
| `postgres:17` | The image and its tag |

Then look around:

```bash
docker ps                                  # is it running?
docker logs my-db                          # what has it printed?
docker exec -it my-db psql -U postgres     # run a command inside it
docker stop my-db                          # stop it
docker rm my-db                            # delete it
```

---

## 6. Packaging your own app: the Dockerfile

Only needed when you want your **own code** to run in a container. Create a file called `Dockerfile`, with no extension:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

| Instruction | What it does |
|---|---|
| `FROM` | The image to start from. Here, a small one with Python installed. |
| `WORKDIR` | Sets the folder inside the image that the next steps run in. Creates it if needed. |
| `COPY` | Copies files from your project into the image |
| `RUN` | Runs a command **while building** the image, such as installing packages |
| `CMD` | The command to run **when the container starts** |

**Why copy `requirements.txt` first?** Docker saves the result of each step and reuses it if nothing has changed. This way, changing your code doesn't reinstall every package.

Build and run it:

```bash
docker build -t my-app .
docker run --rm my-app
```

- `-t my-app` names the image
- `.` means "use the files in this folder"
- `--rm` deletes the container when it finishes

### .dockerignore

Works like `.gitignore`. It keeps files out of the image, which makes it smaller and keeps secrets out:

```text
.git
.venv
.env
__pycache__
```

---

## 7. Running several things together: Compose

Long `docker run` commands are hard to remember. Compose puts the same settings in a file called `docker-compose.yml` that you can commit.

```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    ports:
      - "127.0.0.1:${DB_PORT}:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]
      interval: 5s
      retries: 10

  app:
    build: .
    environment:
      DB_HOST: db
      DB_PORT: 5432
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD: ${DB_PASSWORD}
    depends_on:
      db:
        condition: service_healthy

volumes:
  pgdata:
```

| Key | What it does |
|---|---|
| `services` | The containers to run. `db` and `app` are names you choose. |
| `image` | Use an existing image |
| `build: .` | Build an image from the Dockerfile in this folder |
| `environment` | Variables set inside the container |
| `ports` | Port mapping, `computer:container` |
| `volumes` (in a service) | Where the storage is used |
| `volumes` (at the bottom) | Creates the storage. Must be at the far left, level with `services`. |
| `healthcheck` | How Docker checks that the service is ready |
| `depends_on` | Start this service only after another one |

If you only need a database, leave out the whole `app` section.

The `$$` in the healthcheck is deliberate. It tells Compose to leave the `$` for the container to read, instead of filling in the value itself.

---

## 8. Ports, volumes and environment variables

### Ports

```text
"127.0.0.1:5433:5432"
     |       |    |
     |       |    port inside the container (fixed by the software)
     |       port on your computer (you choose)
     only reachable from this computer
```

If the port on your computer is taken, change the **left** number only.

**Which address do I connect to?**

| Connecting from | Host | Port |
|---|---|---|
| Your computer | `localhost` | The left number (5433) |
| Another container in the same Compose file | The service name (`db`) | The right number (5432) |

Inside a container, `localhost` means the container itself, not your computer.

### Volumes

Anything written inside a container is lost when the container is **deleted**. Use a volume to keep it.

| Type | Example | Use it for |
|---|---|---|
| Named volume | `pgdata:/var/lib/postgresql/data` | Data Docker looks after, such as a database |
| Bind mount | `./data:/app/data` | Sharing a folder from your computer with the container |

### Environment variables

Compose automatically reads a file called `.env` in the same folder, and uses it to fill in `${...}`:

```env
DB_PORT=5433
DB_NAME=my_database
DB_USER=my_user
DB_PASSWORD=my_password
```

The values only reach the container if you list them under `environment`. Add `.env` to `.gitignore`, and commit a `.env.example` with fake values instead.

---

## 9. Steps for any project

1. **Decide what needs a container.** Usually the database first. Add your app only if you need to share or deploy it.
2. **Find the image** on Docker Hub. Prefer official images, and read the page for its settings and storage path.
3. **Pick a version.** Use `postgres:17`, not `postgres:latest`, so that it doesn't change without you knowing.
4. **Create `.env`**, add it to `.gitignore`, and commit a `.env.example`.
5. **Write the Dockerfile and `.dockerignore`**, only if your own code goes in a container.
6. **Write `docker-compose.yml`.**
7. **Check the file.** No output means that it is valid.
   ```bash
   docker compose config --quiet
   ```
8. **Start it.**
   ```bash
   docker compose up -d
   ```
9. **Check that it is running**, and read the logs if it isn't.
   ```bash
   docker compose ps
   docker compose logs
   ```
10. **Do any one-time setup**, such as loading data.
11. **Test it like a new user would.** Clone the repo into a new folder and follow your own README.
12. **Commit** the Compose file, Dockerfile, `.dockerignore` and `.env.example`. Never commit `.env`.

---

## 10. Command reference

### Compose (run from the folder with the Compose file)

| Command | What it does |
|---|---|
| `docker compose up -d` | Creates and starts everything in the background |
| `docker compose up -d --build` | Same, but rebuilds your images first. Use after changing your code. |
| `docker compose ps` | Lists this project's running containers |
| `docker compose logs -f db` | Shows the logs of `db` and keeps following them. `Ctrl+C` to leave. |
| `docker compose exec db bash` | Opens a terminal inside the running `db` container |
| `docker compose run --rm app` | Runs `app` once, then deletes that container |
| `docker compose stop` | Stops the containers but keeps them |
| `docker compose down` | Stops and deletes the containers. Named volumes are kept. |
| `docker compose down -v` | Same, but **also deletes the volumes and their data** |

### Containers

| Command | What it does |
|---|---|
| `docker ps` | Lists running containers |
| `docker ps -a` | Lists all containers, including stopped ones |
| `docker logs <name>` | Shows what a container has printed |
| `docker exec -it <name> bash` | Opens a terminal inside a running container. Try `sh` if there is no `bash`. |
| `docker stop <name>` | Stops a container |
| `docker start <name>` | Starts a stopped container again |
| `docker rm <name>` | Deletes a stopped container |

### Images and volumes

| Command | What it does |
|---|---|
| `docker images` | Lists the images you have |
| `docker pull <image>` | Downloads an image without running it |
| `docker build -t <name> .` | Builds an image from the Dockerfile in this folder |
| `docker rmi <image>` | Deletes an image |
| `docker volume ls` | Lists volumes |
| `docker volume rm <name>` | Deletes a volume **and its data** |

---

## 11. Cleaning up

Images and old containers take up space.

```bash
docker system df       # how much space is being used
docker system prune    # delete stopped containers, unused networks, dangling images and build cache
```

`docker system prune` affects **every** project on your machine, and asks before it deletes. It leaves volumes alone unless you add `--volumes`, so be careful with that option.

---

## 12. Common problems

| Problem | Likely cause and fix |
|---|---|
| `failed to connect to the docker API` or `Cannot connect to the Docker daemon` | Docker isn't running. See [section 4](#4-starting-docker). |
| `port is already allocated` or `address already in use` | Something else uses that port. Change the left number. |
| `validating docker-compose.yml: ...` | A typo or wrong indentation. The message names the key it didn't like. |
| The container stops straight away | Read `docker compose logs`. The reason is usually near the end. |
| Login fails after changing the database password | PostgreSQL only uses those settings when its volume is empty. Change the password inside the database, or run `docker compose down -v` if you can afford to lose the data. |
| My data disappeared | It wasn't in a volume, or `down -v` was used |
| My code changes don't show up | The image still has the old code. Run `docker compose up -d --build`. |
| The app can't reach the database at `localhost` | Inside a container, use the service name (`db`) instead |
| Every setting looks right but the value is blank | Compose can't find `.env`. It should be next to the Compose file. |
