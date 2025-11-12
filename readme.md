# Human Video Analysis System (HVAS)
The Human Video Analysis System provides human video analysis and behavior tracking.

### Software Requirements

We will need below versions of the Softwares for the project setup

|Name|Version|Notes|
|----|-------|-----|
|Python|3.7.11.final.0||
|Fastapi|0.70.0|Rest API framework, no need to install explicitly included into requirements.txt
|Dramatiq|1.11.0|Dramatiq is a background task processing library , no need to install explicitly included into requirements.txt|
|Bazel|3.7.2|Required for building Mediapipe C++ apps|
|RabbitMQ|3.6.10|Required for Dramatiq task scheduler|
|Redis-server|4.0.9|Required for cache|


> **_NOTE:_**  Below are instructions and commands that are applicable to Ubuntu Linux.


## Installation

Build Mediapipe c++ app:

Go to the directory ```/external/mediapipe_master/``` and run below cmd

```
  $ bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1 mediapipe/examples/desktop/holistic_tracking:holistic_tracking_cpu

  $ bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1 mediapipe/examples/desktop/iris_tracking:iris_tracking_cpu
```
Create virtual enviorment:

``` 
$ pip install virtualenv 
$ virtualenv -p /usr/bin/python3 virtualenv_name
```

Install python packages with pip:

```
$ pip install -r requirements.txt
```

Create environment configuration file:

Copy the example environment file and configure it:

```
$ cp .env.example src/.env
```

Edit `src/.env` and update the configuration values according to your setup.

> **Note:** For Docker Compose, you can set the `REDIS_PASSWORD` environment variable. If not set, Redis will run without a password (not recommended for production).
>
> Example:
> ```bash
> export REDIS_PASSWORD=your_secure_password_here
> docker-compose up
> ```

Check RabbitMQ running ```Active``` status:
```
sudo systemctl status rabbitmq-server
```

Check Redis Server running ```Active``` status:
```
sudo systemctl status redis-server
```
## Run Application
> Run without systemd

Activate virtual environment 
```
Source venv/bin/active
```
Dramatiq:
```
dramatiq src.tasks --log-file dramatiq.log --queues pre-process-q process-q post-process-q --worker-shutdown-timeout 18000000
```
Fast Api app:

```
uvicorn src.main:app --reload
```
> Run with systemd

Setup Dramatiq systemd process:

Go to /etc/systemd/system and create hvas-dramatiq.service
```
[Unit]
Description=Human Video Analysis System Dramatiq Task Queue
After=network.target ldconf_init.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu

WorkingDirectory=/path/to/project/working/directory

ExecStart=/path/to/project/virtual/environment/bin/dramatiq src.tasks --log-file dramatiq.log --queues pre-process-q process-q post-process-q --worker-shutdown-timeout 18000000

KillSignal=SIGQUIT

[Install]
WantedBy=multi-user.target
```

Run Dramatiq systemd service:
```
sudo systemctl start hvas-dramatiq.service
```

Check Dramatiq Service running ```Active``` status:
```
sudo systemctl status hvas-dramatiq
```
Enable Dramatiq Service:
```
sudo systemctl enable hvas-dramatiq
```

Setup Fast API Gunicorn systemd process:

Go to /etc/systemd/system and create hvas-fastapi.service

```
[Unit]
Description=Human Video Analysis System FastAPI app
After=network.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu

WorkingDirectory=/path/to/project/working/directory

Environment="PATH=path/to/project/virtual/environment/bin"

ExecStart=/path/to/project/virtual/environment/bin/gunicorn --workers 3 --worker-class uvicorn.workers.UvicornWorker --bind 127.0.0.1:8000 src.main:app

[Install]
WantedBy=multi-user.target
```

Run Fast api systemd service:
```
sudo systemctl start hvas-fastapi.service
```

Check Fast Api Service running ```Active``` status:
```
sudo systemctl status hvas-fastapi
```

Enable Fast Api Service:
```
sudo systemctl enable hvas-fastapi
```

### API Resources

  - [GET /health](#check-health)
  - [POST /video/start-analysis-process](#post-start-analysis-process)

### GET /health

Example: http://127.0.0.1:8000/health

Response body:

    Response(
        response="Human Video Analysis service is running....",
        status=200
    )

### POST /video/start-analysis-process

Example: Create – POST  http://127.0.0.1:8000/video/start-annotation-process

Request headers:
```
pwd-id: 1209 
request-id: 12345676543
session-id: 12345676543-1209
```

Request body:

    {
		"input_video_path": "/path/to/input/video.mp4",
	    "output_dir_path": "/path/to/destination/directory",
	    "configuration" : {
	    	"execution": {
	    		"emotion": 1,
			    "hand_gesture": 1,
			    "speak": 1,
			    "visual": 1,
			    "face_mesh_video_writer": 0,
			    "openface": 0
	    	},
	    	"notification":{
	    		"notify": 0,
    			"notify_url": ""
	    	}
	    }
    }

Response body:
    
    Response(
        response="video xyz has been successfully submitted for processing video_path",
        status=200
    )


## Reactions detection Coverage

![reaction_coverage.png](reaction_coverage.png)

## Changelog
- Version 1.0.0 : Basic Flask app for with REST for reaction detection
- Version 1.1.0 : Code refactoring, cache migration, Upgraded to Fast API