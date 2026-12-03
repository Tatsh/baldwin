from __future__ import annotations

from typing import TYPE_CHECKING

from git import GitCommandError

from baldwin.main import baldwin

if TYPE_CHECKING:
    from pathlib import Path

    from click.testing import CliRunner
    from pytest_mock import MockerFixture
    import pytest


def _mock_anyio_path(mocker: MockerFixture,
                     *,
                     exists: object,
                     is_file: object = True,
                     open_side_effect: BaseException | type[BaseException] | None = None) -> None:
    """
    Install a mocked ``anyio.Path`` for tests.

    ``__truediv__``, ``parent``, and every async method all return the same configurable
    mock so arbitrary path traversal works.

    Parameters
    ----------
    mocker : MockerFixture
        The pytest-mock fixture.
    exists : object
        Either a single boolean or a list of booleans passed to ``exists.side_effect``.
    is_file : object
        Either a single boolean or a list of booleans passed to ``is_file.side_effect``.
    open_side_effect : BaseException | type[BaseException] | None
        If provided, ``open`` raises this on every call.
    """
    anyio_path = mocker.patch('baldwin.lib.anyio.Path')
    node = anyio_path.return_value
    node.__truediv__.return_value = node
    node.parent = node
    if isinstance(exists, list):
        node.exists = mocker.AsyncMock(side_effect=exists)
    else:
        node.exists = mocker.AsyncMock(return_value=exists)
    if isinstance(is_file, list):
        node.is_file = mocker.AsyncMock(side_effect=is_file)
    else:
        node.is_file = mocker.AsyncMock(return_value=is_file)
    if open_side_effect is not None:
        node.open = mocker.AsyncMock(side_effect=open_side_effect)
    else:
        handle = mocker.AsyncMock()
        handle.aclose = mocker.AsyncMock()
        node.open = mocker.AsyncMock(return_value=handle)
    node.resolve = mocker.AsyncMock(return_value=node)


def test_commit(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    mocker.patch('baldwin.lib.is_binary', return_value=False)
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = ['untracked1']
    changed_file = mocker.MagicMock()
    changed_file.a_path = 'changed1'
    deleted_file = mocker.MagicMock()
    deleted_file.a_path = 'deleted1'
    repo.return_value.index.diff.return_value = [changed_file, deleted_file]
    _mock_anyio_path(mocker, exists=[True, False])
    runner.invoke(baldwin, ('auto-commit',))
    assert repo.return_value.index.add.called
    assert repo.return_value.index.remove.called
    assert repo.return_value.index.commit.called


def test_commit_no_files(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    _mock_anyio_path(mocker, exists=True)
    runner.invoke(baldwin, ('auto-commit',))
    assert not repo.return_value.index.add.called
    assert not repo.return_value.index.remove.called
    assert not repo.return_value.index.commit.called


def test_commit_no_add(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    deleted_file = mocker.MagicMock()
    deleted_file.a_path = 'deleted1'
    repo.return_value.index.diff.return_value = [deleted_file]
    _mock_anyio_path(mocker, exists=False)
    runner.invoke(baldwin, ('auto-commit',))
    assert not repo.return_value.index.add.called
    assert repo.return_value.index.remove.called
    assert repo.return_value.index.commit.called


def test_commit_no_delete(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    mocker.patch('baldwin.lib.is_binary', return_value=False)
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = ['untracked1']
    changed_file = mocker.MagicMock()
    changed_file.a_path = 'changed1'
    repo.return_value.index.diff.return_value = [changed_file]
    _mock_anyio_path(mocker, exists=True)
    runner.invoke(baldwin, ('auto-commit',))
    assert repo.return_value.index.add.called
    assert not repo.return_value.index.remove.called
    assert repo.return_value.index.commit.called


def test_commit_ignore_unreadable_files(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = ['untracked1']
    changed_file = mocker.MagicMock()
    changed_file.a_path = 'changed1'
    deleted_file = mocker.MagicMock()
    deleted_file.a_path = 'deleted1'
    repo.return_value.index.diff.return_value = [changed_file, deleted_file]
    _mock_anyio_path(mocker, exists=[True, False], is_file=True, open_side_effect=PermissionError)
    runner.invoke(baldwin, ('auto-commit',))
    assert len(repo.return_value.index.add.call_args[0][0]) == 1
    assert repo.return_value.index.remove.called
    assert repo.return_value.index.commit.called


def test_commit_ignore_binary_untracked_files(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.resources')
    mocker.patch('baldwin.lib.is_binary', return_value=True)
    which = mocker.patch('baldwin.lib.which')
    which.return_value = None
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = ['untracked1']
    changed_file = mocker.MagicMock()
    changed_file.a_path = 'changed1'
    repo.return_value.index.diff.return_value = [changed_file]
    _mock_anyio_path(mocker, exists=True, is_file=True)
    runner.invoke(baldwin, ('auto-commit',))
    assert len(repo.return_value.index.add.call_args[0][0]) == 1
    assert not repo.return_value.index.remove.called
    assert repo.return_value.index.commit.called


def test_commit_no_push_without_config(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config', return_value={})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 0
    assert not repo.return_value.git.push.called


def test_commit_push(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config',
                 return_value={'baldwin': {
                     'push_remotes': ['origin', 'backup']
                 }})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 0
    assert repo.return_value.git.push.call_args_list == [
        mocker.call('origin', 'HEAD'), mocker.call('backup', 'HEAD')
    ]


def test_commit_push_failure_tries_all_remotes(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config',
                 return_value={'baldwin': {
                     'push_remotes': ['origin', 'backup']
                 }})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    error = GitCommandError('push', 128)
    repo.return_value.git.push.side_effect = [error, error, error, error, None]
    sleep = mocker.patch('baldwin.lib.sleep', new=mocker.AsyncMock())
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 1
    assert repo.return_value.git.push.call_args_list == [
        *(mocker.call('origin', 'HEAD'),) * 4,
        mocker.call('backup', 'HEAD')
    ]
    assert sleep.call_args_list == [mocker.call(1), mocker.call(2), mocker.call(4)]


def test_commit_push_succeeds_after_retry(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('baldwin.lib.Path')
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config', return_value={'baldwin': {'push_remotes': ['origin']}})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    repo.return_value.git.push.side_effect = [GitCommandError('push', 128), None]
    sleep = mocker.patch('baldwin.lib.sleep', new=mocker.AsyncMock())
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 0
    assert repo.return_value.git.push.call_count == 2
    sleep.assert_called_once_with(1)


def test_commit_push_uses_ssh_key_credential(runner: CliRunner, mocker: MockerFixture,
                                             monkeypatch: pytest.MonkeyPatch,
                                             tmp_path: Path) -> None:
    key = tmp_path / 'baldwin-ssh-key'
    key.write_text('key')
    monkeypatch.setenv('CREDENTIALS_DIRECTORY', str(tmp_path))
    monkeypatch.setenv('HOME', str(tmp_path))
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config', return_value={'baldwin': {'push_remotes': ['origin']}})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 0
    repo.return_value.git.custom_environment.assert_called_once_with(
        GIT_SSH_COMMAND=f'ssh -i {key} -o IdentitiesOnly=yes')
    repo.return_value.git.push.assert_called_once_with('origin', 'HEAD')


def test_commit_push_without_ssh_key_credential(runner: CliRunner, mocker: MockerFixture,
                                                monkeypatch: pytest.MonkeyPatch,
                                                tmp_path: Path) -> None:
    monkeypatch.setenv('CREDENTIALS_DIRECTORY', str(tmp_path))
    monkeypatch.setenv('HOME', str(tmp_path))
    mocker.patch('baldwin.lib.platformdirs.user_data_path')
    mocker.patch('baldwin.lib.get_config', return_value={'baldwin': {'push_remotes': ['origin']}})
    repo = mocker.patch('baldwin.lib.Repo')
    repo.return_value.untracked_files = []
    repo.return_value.index.diff.return_value = []
    _mock_anyio_path(mocker, exists=True)
    result = runner.invoke(baldwin, ('auto-commit',))
    assert result.exit_code == 0
    repo.return_value.git.custom_environment.assert_called_once_with()
    repo.return_value.git.push.assert_called_once_with('origin', 'HEAD')
