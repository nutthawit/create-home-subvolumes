# sudo ~/.virtualenvs/nulee/bin/python create_home_subvolumes.py -c home_subvolumes.toml -u $USER

import subprocess
import os
import tempfile
import shutil
import argparse
import btrfsutil
import tomllib
# from pprint import pprint
from pathlib import Path
import pwd


def read_config(file_path):
    """
    Read configuration from a TOML file
    """
    try:
        with open(file_path, "rb") as f:
            config = tomllib.load(f)
        return config
    except FileNotFoundError:
        print(f"Error: Config file '{file_path}' not found!")
        return None
    except Exception as e:
        print(f"Error reading config: {e}")
        return None


def get_all_paths(config_data, username):
    """
    Extract all 'path' values from the configuration
    """
    paths = []

    # Iterate through all top-level keys
    # (like 'cosmic-config', 'crate-registry', etc.)
    for section_name, section_data in config_data.items():
        # Skip the 'title' key since it doesn't have a 'path'
        if section_name == 'title':
            continue

        # Check if this section has a 'path' key
        if 'path' in section_data:
            paths.append(section_data['path'])

    user_home = get_user_home(username)
    full_paths = [str(user_home / path) for path in paths]

    return full_paths


def get_user_home(username):
    """Get home directory for a specific user"""
    try:
        user_info = pwd.getpwnam(username)
        return Path(user_info.pw_dir)
    except KeyError:
        raise ValueError(f"User '{username}' not found")
    except Exception as e:
        raise RuntimeError(f"Error getting home directory: {e}")


def create_subvolumes(paths, username):
    for path in paths:
        if btrfsutil.is_subvolume(path):
            continue
        else:
            if is_dir_exists(path):
                backup_data(path)
                new_btrfs_subvolume(path)
                change_owner(path, username)
                restore_data(path)
                remove_backup(path)
            else:
                new_btrfs_subvolume(path)


def change_owner(path, username):
    user_info = pwd.getpwnam(username)
    uid = user_info.pw_uid
    gid = user_info.pw_gid
    os.chown(path, uid, gid)


def is_dir_exists(path):
    return os.path.exists(path) and os.path.isdir(path)


def backup_data(path):
    # move dir
    src = path
    dst = path + "-old"
    shutil.move(src, dst)


def new_btrfs_subvolume(path):
    btrfsutil.create_subvolume(path)


def restore_data(path):
    src = path + "-old"
    dst = path

    for item in os.listdir(src):
        src_path = os.path.join(src, item)
        dst_path = os.path.join(dst, item)

        if os.path.isdir(src_path):
            shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
        else:
            shutil.copy2(src_path, dst_path)


def remove_backup(path):
    shutil.rmtree(path + "-old")


def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='Generate paths with specific user home directory')
    parser.add_argument('--user', '-u',
                        help='Username to use for home directory')
    parser.add_argument('--config', '-c', help='Path to TOML config file')
    args = parser.parse_args()

    # Read the configuration
    config = read_config(args.config)

    # Get subvolume paths
    paths = get_all_paths(config, args.user)

    # Create btrfs subvolumes
    create_subvolumes(paths, args.user)

    # Append to fstab
    uuid = get_btrfs_uuid_simple("/dev/nvme0n1p2")
    for path in paths:
        entry = gen_fstab_entry(uuid, path)
        append_to_fstab(entry)


def append_to_fstab(entry, comment=None):
    """
    Simple function to append an entry to /etc/fstab
    """
    fstab_path = "/etc/fstab"

    # Check root privileges
    if os.geteuid() != 0:
        print("Error: Must be run as root")
        return False

    try:
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as temp_file:
            temp_path = temp_file.name

            # Copy existing fstab content
            if os.path.exists(fstab_path):
                with open(fstab_path, 'r') as original:
                    temp_file.write(original.read())

            # Add new entry
            if comment:
                temp_file.write(f"\n# {comment}\n")
            temp_file.write(f"{entry}\n")

        # Replace original file with temp file
        shutil.move(temp_path, fstab_path)
        os.chmod(fstab_path, 0o644)  # Restore proper permissions

        return True

    except Exception as e:
        print(f"Error updating fstab: {e}")
        # Clean up temp file if it exists
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.unlink(temp_path)
        return False


def get_btrfs_uuid_simple(device):
    """
    Simple one-liner to get Btrfs UUID
    """
    try:
        if device:
            cmd = f"blkid -s UUID -o value {device}"
        else:
            cmd = "blkid -t TYPE=btrfs -o value -s UUID | head -1"

        result = subprocess.run(cmd, shell=True,
                                capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except Exception as e:
        print(f"Error get btrfs uuid: {e}")
        return None


def gen_fstab_entry(uuid, path):
    # UUID=$uudi btrfs subvol=/home/tie/.mozilla,compress=zstd:1 0 0
    return f"UUID={uuid} {path}\t\tbtrfs\tsubvol={path},compress=zstd:1 0 0"


if __name__ == "__main__":
    main()
