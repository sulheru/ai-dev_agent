from enum import Enum


class SessionStatus(str, Enum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RunStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    RUNNING = "running"
    WAITING_FOR_USER = "waiting_for_user"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StepType(str, Enum):
    PLANNING = "planning"
    CONTEXT_BUILDING = "context_building"
    TOOL_EXECUTION = "tool_execution"
    OBSERVATION = "observation"
    EVALUATION = "evaluation"
    REPLANNING = "replanning"
    FINALIZATION = "finalization"
    USER_WAIT = "user_wait"


class ToolCallStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"
    TIMED_OUT = "timed_out"


class ToolExecutionStatus(str, Enum):
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"
    TIMED_OUT = "timed_out"
    CANCELLED = "cancelled"


class ObservationType(str, Enum):
    SUCCESS = "success"
    WARNING = "warning"
    RECOVERABLE_ERROR = "recoverable_error"
    BLOCKING_ERROR = "blocking_error"
    VALIDATION_SUCCESS = "validation_success"
    VALIDATION_FAILURE = "validation_failure"
    AMBIGUITY = "ambiguity"


class ToolSafetyLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class MessageRole(str, Enum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


class MessageType(str, Enum):
    USER_MESSAGE = "user_message"
    AGENT_UPDATE = "agent_update"
    AGENT_QUESTION = "agent_question"
    DECISION_REQUEST = "decision_request"
    SYSTEM_MESSAGE = "system_message"
