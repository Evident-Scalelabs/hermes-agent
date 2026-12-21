"""Both ends of a managed worker handoff require Linux peer credentials."""

import io
import socket

import pytest

from agent.managed_worker_detach.channel import DetachableChannel
from gateway.session_detached_workers import _handshake
from persistence.core.errors import AuthorityRefusal


@pytest.mark.platforms("macos")
def test_worker_rejects_a_peer_without_pid_and_uid(tmp_path):
    channel = DetachableChannel(io.BytesIO(), str(tmp_path / "worker.sock"), {})
    peer, owner = socket.socketpair()
    with peer, owner:
        assert channel._reattach(peer) is False


@pytest.mark.platforms("macos")
def test_owner_refuses_handoff_before_connecting_without_peer_credentials(tmp_path):
    record = dict(pid=1, birth=1, execution_id="x", generation=1, socket=str(tmp_path / "worker.sock"))
    with pytest.raises(AuthorityRefusal, match="permission_denied"):
        _handshake(record)
