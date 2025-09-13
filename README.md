# Create Home subvolumes

[![PyPI - Version](https://img.shields.io/pypi/v/create-home-subvolumes.svg)](https://pypi.org/project/create-home-subvolumes)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/create-home-subvolumes.svg)](https://pypi.org/project/create-home-subvolumes)

-----

## Table of Contents

- [Installation](#installation)
- [License](#license)
- [Usage](#Usage)

## Installation

```console
pip install create-home-subvolumes
```

## License

`create-home-subvolumes` is distributed under the terms of the [MIT](https://spdx.org/licenses/MIT.html) license.

## Usage

1. Create `home_subvolumes.toml` with follow contents:

```toml
title = "The subvolumes configuration under $HOME"

[document]
path = "Documents"
[download]
path = "Downloads"
[music]
path = "Music"
[picture]
path = "Pictures"
[video]
path = "Videos"
[project]
path = "projects"
[ssh]
path = ".ssh"
[mozilla]
path = ".mozilla"
[dotfile]
path = ".sway-dotfiles"
[personal-bin]
path = "bin"
[rust-toolchains]
path = ".rustup"
[crate-registry]
path = ".cargo"
[helix-config]
path = ".config/helix"
[helix-sourcecode]
path = "helix"
[fzf-sourcecode]
path = ".fzf"
[cosmic-config]
path = ".config/cosmic"
```

2. Create subvolumes with:

```bash
sudo create-home-subvolumes -c home_subvolumes.toml -u $USER
```
