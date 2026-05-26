from backend.core.contracts import ChatResponse, ChatResponseMetadata, ConversationState, EvidenceBundle, RuntimeTrace, UIAction


class UIActionBuilder:
    def build(self, evidence: EvidenceBundle) -> list[UIAction]:
        if evidence.map_result_ids and evidence.result_count >= 15:
            return [
                UIAction(
                    type="show_on_map",
                    label="View on map",
                    result_count=evidence.result_count,
                    result_ids=evidence.map_result_ids,
                    metadata={"message": f"We found {evidence.result_count:,} matching records. Would you like to view them on the map?"},
                )
            ]
        return []


class ResponseComposer:
    def compose(
        self,
        session_id: str,
        answer: str,
        evidence: EvidenceBundle,
        ui_actions: list[UIAction],
        state: ConversationState,
        trace: RuntimeTrace,
    ) -> ChatResponse:
        if ui_actions and ui_actions[0].metadata.get("message") and ui_actions[0].metadata["message"] not in answer:
            answer = f"{answer}\n\n{ui_actions[0].metadata['message']}"
        return ChatResponse(
            session_id=session_id,
            answer=answer,
            evidence=evidence,
            metadata=ChatResponseMetadata(
                route_used=evidence.route,
                citations=evidence.citations,
                sql_query=evidence.sql_query,
                result_count=evidence.result_count,
                data_as_of=evidence.data_as_of,
                ui_actions=ui_actions,
                conversation_state=state,
                trace=trace,
                tool_calls=trace.tool_calls,
                map_result_ids=evidence.map_result_ids,
                map_followup=evidence.map_followup,
            ),
        )
