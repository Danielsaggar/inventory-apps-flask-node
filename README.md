# inventory-apps-flask-node
This repository contains two implementations of an inventory application for educational purposes in the universidad del norte. The idea is to show how to build a simple app with frontend and backend using Flask (Python) and Node.js (Express)

source .venv/Scripts/activate
python app.py

npm start

### python
```cmd
    docker build -f docker/python/Dockerfile -t python-test .
```
```cmd
    docker run -p 5000:5000 python-test
```

### node
```cmd
    docker build -f docker/node/Dockerfile -t node-test .
```
```cmd
    docker run -p 3000:3000 node-test
```