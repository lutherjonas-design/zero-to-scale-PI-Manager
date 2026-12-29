from abc import ABC, abstractmethod


class SocketServerInterface(ABC):
    @abstractmethod
    def start(self) -> None:
        """Starts the Server in the background (Thread/Task)."""
        pass
    @abstractmethod
    def stop(self) -> None:
        """Stops the Server and cleans up."""
        pass
y