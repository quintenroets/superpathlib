# Superpathlib
[![PyPI version](https://badge.fury.io/py/superpathlib.svg)](https://badge.fury.io/py/superpathlib)
![PyPI downloads](https://img.shields.io/pypi/dm/superpathlib)
![Python version](https://img.shields.io/badge/python-3.11+-brightgreen)
![Operating system](https://img.shields.io/badge/os-linux%20%7c%20macOS-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)

Maximize your productivity with minimal code!

Superpathlib is an enhanced version of Python's standard [pathlib](https://docs.python.org/3/library/pathlib.html), designed to make file operations more intuitive and extend functionality without compromising performance. It builds on pathlib by introducing additional properties, methods, and shortcuts that simplify common file manipulations and reduce boilerplate code.

For custom operations, the package supports subclassing, which has been added to the standard library in [python3.12](https://docs.python.org/3/whatsnew/3.12.html).

## Key features:
* Read and write content in various formats such as text, bytes, YAML and JSON
* Access and modify file metadata like file size and modification time
* Utility methods:
    * `rmtree` to remove directories recursively
    * `copy_to` to copy content
    * `tempfile` to create and use temporary files

## Usage

```shell
from superpathlib import Path

path = Path(filename)
```

### 1) Use properties to read & write path content in different formats
* text
* byte_content
* lines
* yaml
* json

read-only:
* cached_yaml: yaml content, cached as json next to the file

gpg-encrypted on disk:
* encrypted: prefix any of the above to read & write plaintext (e.g. `path.encrypted.json`)

examples:

```shell
path.json = {key: value}
path.encrypted.json = {key: secret}

for line in path.lines:
    if interesting(line):
        process(line)
```
### 2) Use instance properties to get/set file metadata:
* get:
    * size: filesize
    * is_empty: empty directory, empty file, or missing path
    * filetype: content type of a file
    * content_hash: sha256 of a file or directory
* get & set:
    * mtime: modified time

examples:

```shell
path_new.mtime = path_old.mtime

if path.filetype == "video":
    process(path)
```
### 3) Use class properties to access commonly used directories:
* docs
* assets
* ..

example:

```shell
names_path = Path.script_assets / 'names'
names = names_path.lines
```
### 4) Use additional functionality
* rmtree(): remove directory recursively
* copy_to(dest): copy content to dest
* tempfile(): create temporary file that can be used as context manager

example:

```shell
with Path.tempfile() as tmp:
    do_work(logfile=tmp)
    log = tmp.text
process(log)
```
### 5) Enhance existing functionality
* Automatically create parents when writing files, creating new files, renaming files, ..
* Return default values when path does not exist (e.g. size = 0, lines=[])
* Support replacing existing directories in addition to files

### 6) Inherit from superpathlib Path to define your own additional functionality:

example:

```shell
import superpathlib

class Path(superpathlib.Path):
    HOME = superpathlib.classproperty(lambda cls: cls("/mnt/home"))

    def count_children(self):
        return sum(1 for _ in self.iterdir())
```

The standard pathlib library supports this for Python versions starting from [python3.12](https://docs.python.org/3/whatsnew/3.12.html).

## Installation

```shell
pip install superpathlib
```
or
```shell
pip install superpathlib[full]
```
to include additional dependencies like PyYAML for handling YAML files

or

Manually install the packages corresponding with the features you want to use:
* Packages listed in pyproject.toml
