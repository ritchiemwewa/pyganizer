# Installation

## From PyPI

pyGanizer is available on PyPI as `pyganizer` or `pyganiser`. Below are instructions on how to install both the library and CLI util:

Install the library:

```shell
pip install pyganizer
```

Install the library with the CLI extra:

```shell
pip install 'pyganizer[cli]'
```

## Docker Image

If you prefer running the CLI utility inside a docker container, a `Dockerfile` is provided.

```shell
docker build -t pyganizer-cli .
```

> This assumes your current working directory is `pyganizer/`

## Nix

For Nix users, a `shell.nix` is provided. Once you enter the shell, you will be able to do stuff.

```shell
nix-shell
```
