CREATE TABLE IF NOT EXISTS chatbot_conversations (
    id bigserial PRIMARY KEY,
    session_id text NOT NULL,
    user_id text,
    question text NOT NULL,
    answer text NOT NULL,
    trace_id text,
    evidence jsonb NOT NULL DEFAULT '{}'::jsonb,
    tool_calls jsonb NOT NULL DEFAULT '[]'::jsonb,
    created_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_chatbot_conversations_session_created
ON chatbot_conversations(session_id, created_at DESC);

CREATE TABLE IF NOT EXISTS chatbot_feedback (
    id bigserial PRIMARY KEY,
    conversation_id bigint REFERENCES chatbot_conversations(id),
    trace_id text,
    user_id text,
    feedback text NOT NULL,
    comment text,
    created_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_chatbot_feedback_trace_id
ON chatbot_feedback(trace_id);
