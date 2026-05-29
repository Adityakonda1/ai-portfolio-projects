from collections import defaultdict
from queue import Queue

from app.schemas.workflow import WorkflowEvent


class InMemoryEventBus:
    def __init__(self) -> None:
        self._channels: dict[int, list[Queue[WorkflowEvent]]] = defaultdict(list)

    def publish(self, workflow_id: int, event: WorkflowEvent) -> None:
        for queue in self._channels[workflow_id]:
            queue.put(event)

    def subscribe(self, workflow_id: int) -> Queue[WorkflowEvent]:
        queue: Queue[WorkflowEvent] = Queue()
        self._channels[workflow_id].append(queue)
        return queue


event_bus = InMemoryEventBus()
