### Summary
This project is a simple task of provisioning SQL/NoSQL DBs, and a code to provide healt-checking for DBs through API calls.

### Installation & Setup
1. Clone the project and run `cd mock_task`
2. Run `docker build -t code:latest` to create the code's docker image. If you intend to change the docker image name or version, make sure it is compatible with the image used in docker compose file. 
3. Run `docker compose up -d` to setup the containers. [Caution: Make sure that there is no other service running on ports that are being mapped by this stack; including 8000, 5432, and 6379]
4. In case of checking if both DB containers are operating well, run `curl localhost:8000/health`

### TODO to improve this stack
- [ ] Provide secure communication (TLS on all services)
- [ ] Mount customized configuration for DBs
- [ ] Figure out why Redis needs a persistent volume

### Interesting point (worth further investigation)
- I tried changing the compose file's path and trying to run it again, and it worked. I expected it not to, because I thought the project name is based on filesystem path. Yet because of the `name` directive, the project is explicitly named and therefore does not rely on file path.
