from contextlib import contextmanager
import errno
import os
from pathlib import Path


@contextmanager
def guard(path):
    if path.parent.resolve() != Path.home().resolve() / ".dev-skills":
        raise ValueError("用户数据目录已重定向")
    path.parent.mkdir(mode=0o700, exist_ok=True)
    guard_path = path.with_suffix(".guard")
    if guard_path.is_symlink() or path.is_symlink():
        raise ValueError("锁路径不能是链接")
    with guard_path.open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise ValueError("另一进程正在写入，请稍后重试。") from error
            raise
        yield guard_path


@contextmanager
def write_lock(path):
    lock = path.with_suffix(".lock")
    with guard(lock) as owner:
        try:
            os.link(owner, lock)
        except FileExistsError:
            if not lock.samefile(owner):
                raise ValueError("检测到旧版锁。确认所有旧版写入都已停止后，用 recover-lock --legacy-stopped 恢复。")
        try:
            yield
        finally:
            if not lock.is_symlink() and lock.samefile(owner):
                lock.unlink()


def recover_lock(path):
    lock = path.with_suffix(".lock")
    with guard(lock) as owner:
        if not lock.exists():
            return {"recovered": False}
        if not lock.is_file() or lock.samefile(owner) or lock.stat().st_size or lock.stat().st_nlink != 1:
            raise ValueError("仅支持恢复旧版空锁文件，未改动。")
        lock.unlink()
        return {"recovered": True}
