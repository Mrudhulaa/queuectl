## CLI Demo Video
[Watch the demo here](https://drive.google.com/file/d/1oGkO7nghbGnb1jny7JX2xdQwOka2O-Qr/view?usp=sharing)
pip3 install click
python3 -m queuectl enqueue '{"id": "job1", "command": "echo Hello"}'
python3 -m queuectl list
python3 -m queuectl list --state pending
python3 -m queuectl list --state completed
python3 -m queuectl list --state dead
python3 -m queuectl worker start --count 1
python3 -m queuectl status
