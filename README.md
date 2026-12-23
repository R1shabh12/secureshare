# SecureShare

A local file encryption and sharing prototype using Fernet authenticated encryption and temporary download links.

## Getting started

```bash
python -m pip install -r requirements.txt
python main.py key local/key.txt
python main.py encrypt sample.txt local/sample.enc --key local/key.txt
python main.py decrypt local/sample.enc local/recovered.txt --key local/key.txt
python main.py share local/sample.enc --key local/key.txt --name sample.txt --minutes 2
```
Open the printed localhost link in your browser. Press Ctrl+C to stop the server.

## Notes

This is a learning project, not a production file sharing service. The server binds only to localhost, links expire while the process runs, and the file is decrypted in memory. Keep the key private and do not upload the `local/` directory. The example file contains no personal information. No internet access or remote access is provided.

## Tests

```bash
python -m unittest discover -s tests
```
