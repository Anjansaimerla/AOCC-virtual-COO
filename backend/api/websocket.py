"""WebSocket — Real-time updates from Ops & Sales Agents to the frontend."""

import asyncio
import json
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from ..agents.ops_agent import ops_agent
from ..agents.sales_agent import sales_agent
from ..agents.support_agent import support_agent
from ..agents.finance_agent import finance_agent
from ..a2a.protocol import a2a_protocol
from ..core.logger import api_logger


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        api_logger.info(f"WebSocket connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        api_logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, data: dict):
        """Send data to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(data)
            except Exception:
                disconnected.append(connection)

        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)

    async def broadcast_sales_update(self):
        """Broadcasts a ping to force the Sales WebSocket connection to pull new data"""
        pass  # We use continuous loops per-endpoint

    async def broadcast_support_update(self):
        """Broadcasts a ping to force the Support WebSocket connection to pull new data"""
        pass  # We use continuous loops per-endpoint

    async def broadcast_finance_update(self):
        """Broadcasts a ping to force the Finance WebSocket connection to pull new data"""
        pass  # We use continuous loops per-endpoint


manager = ConnectionManager()


# ─── Ops Agent WebSocket ───────────────────────────────────────

async def ws_ops_endpoint(websocket: WebSocket):
    """WebSocket endpoint for Ops Agent real-time updates."""
    await manager.connect(websocket)

    try:
        # Send initial status
        await websocket.send_json({
            "type": "status_update",
            "data": ops_agent.get_status(),
        })

        # Broadcast loop
        last_finding_count = len(ops_agent.findings)
        last_alert_count = len(ops_agent.alerts)
        last_esc_count = len(ops_agent.escalations)
        last_comm_count = len(a2a_protocol.message_log)

        while True:
            await asyncio.sleep(2)  # Check every 2 seconds

            # Send status update
            await websocket.send_json({
                "type": "status_update",
                "data": ops_agent.get_status(),
            })

            # Send new findings
            current_findings = len(ops_agent.findings)
            if current_findings > last_finding_count:
                new_findings = ops_agent.findings[last_finding_count:]
                for f in new_findings:
                    await websocket.send_json({
                        "type": "new_finding",
                        "data": f.model_dump(mode="json"),
                    })
                last_finding_count = current_findings

            # Send new alerts
            current_alerts = len(ops_agent.alerts)
            if current_alerts > last_alert_count:
                new_alerts = ops_agent.alerts[last_alert_count:]
                for a in new_alerts:
                    await websocket.send_json({
                        "type": "alert",
                        "data": a.model_dump(mode="json"),
                    })
                last_alert_count = current_alerts

            # Send new escalations
            current_esc = len(ops_agent.escalations)
            if current_esc > last_esc_count:
                new_esc = ops_agent.escalations[last_esc_count:]
                for e in new_esc:
                    await websocket.send_json({
                        "type": "new_escalation",
                        "data": e.model_dump(mode="json"),
                    })
                last_esc_count = current_esc

            # Send new A2A comms
            current_comms = len(a2a_protocol.message_log)
            if current_comms > last_comm_count:
                new_entries = a2a_protocol.message_log[last_comm_count:]
                for entry in new_entries:
                    await websocket.send_json({
                        "type": "a2a_message",
                        "data": {
                            "id": entry.message.id,
                            "from_agent": entry.message.from_agent,
                            "to_agent": entry.message.to_agent,
                            "content": entry.message.content,
                            "severity": entry.message.severity,
                            "timestamp": entry.message.timestamp.isoformat(),
                        },
                    })
                last_comm_count = current_comms

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        api_logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


# ─── Sales Agent WebSocket ─────────────────────────────────────

async def ws_sales_endpoint(websocket: WebSocket):
    """WebSocket endpoint for Sales Agent real-time updates."""
    await manager.connect(websocket)

    try:
        # Send initial status
        await websocket.send_json({
            "type": "sales_status_update",
            "data": sales_agent.get_status(),
        })

        # Track counts for delta-based updates
        last_finding_count = len(sales_agent.findings)
        last_alert_count = len(sales_agent.alerts)
        last_esc_count = len(sales_agent.escalations)
        last_rec_count = len(sales_agent.recommendations)

        while True:
            await asyncio.sleep(2)

            # Status update
            await websocket.send_json({
                "type": "sales_status_update",
                "data": sales_agent.get_status(),
            })

            # New findings
            current_findings = len(sales_agent.findings)
            if current_findings > last_finding_count:
                new_findings = sales_agent.findings[last_finding_count:]
                for f in new_findings:
                    await websocket.send_json({
                        "type": "sales_finding",
                        "data": f.model_dump(mode="json"),
                    })
                last_finding_count = current_findings

            # New alerts
            current_alerts = len(sales_agent.alerts)
            if current_alerts > last_alert_count:
                new_alerts = sales_agent.alerts[last_alert_count:]
                for a in new_alerts:
                    await websocket.send_json({
                        "type": "sales_alert",
                        "data": a.model_dump(mode="json"),
                    })
                last_alert_count = current_alerts

            # New escalations
            current_esc = len(sales_agent.escalations)
            if current_esc > last_esc_count:
                new_esc = sales_agent.escalations[last_esc_count:]
                for e in new_esc:
                    await websocket.send_json({
                        "type": "sales_escalation",
                        "data": e.model_dump(mode="json"),
                    })
                last_esc_count = current_esc

            # Updated recommendations
            current_recs = len(sales_agent.recommendations)
            if current_recs != last_rec_count:
                await websocket.send_json({
                    "type": "sales_recommendations",
                    "data": sales_agent.get_recommendations(),
                })
                last_rec_count = current_recs

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        api_logger.error(f"Sales WebSocket error: {e}")
        manager.disconnect(websocket)


# ─── Support Agent WebSocket ───────────────────────────────────

async def ws_support_endpoint(websocket: WebSocket):
    """WebSocket endpoint for Support Agent real-time updates."""
    await manager.connect(websocket)

    try:
        # Send initial status
        await websocket.send_json({
            "type": "support_status_update",
            "data": support_agent.get_status(),
        })

        # Track counts for delta-updates
        last_finding_count = len(support_agent.findings)
        last_alert_count = len(support_agent.alerts)
        last_esc_count = len(support_agent.escalations)

        while True:
            await asyncio.sleep(2)

            # Status update
            await websocket.send_json({
                "type": "support_status_update",
                "data": support_agent.get_status(),
            })

            # New findings
            current_findings = len(support_agent.findings)
            if current_findings > last_finding_count:
                new_findings = support_agent.findings[last_finding_count:]
                for f in new_findings:
                    await websocket.send_json({
                        "type": "support_finding",
                        "data": f.model_dump(mode="json"),
                    })
                last_finding_count = current_findings

            # New alerts
            current_alerts = len(support_agent.alerts)
            if current_alerts > last_alert_count:
                new_alerts = support_agent.alerts[last_alert_count:]
                for a in new_alerts:
                    await websocket.send_json({
                        "type": "support_alert",
                        "data": a.model_dump(mode="json"),
                    })
                last_alert_count = current_alerts

            # New escalations
            current_esc = len(support_agent.escalations)
            if current_esc > last_esc_count:
                new_esc = support_agent.escalations[last_esc_count:]
                for e in new_esc:
                    await websocket.send_json({
                        "type": "support_escalation",
                        "data": e.model_dump(mode="json"),
                    })
                last_esc_count = current_esc

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        api_logger.error(f"Support WebSocket error: {e}")
        manager.disconnect(websocket)


# ─── Finance Agent WebSocket ───────────────────────────────────

async def ws_finance_endpoint(websocket: WebSocket):
    """WebSocket endpoint for Finance Agent real-time updates."""
    await manager.connect(websocket)

    try:
        # Send initial status
        await websocket.send_json({
            "type": "finance_status_update",
            "data": finance_agent.get_status(),
        })

        # Track counts for delta-updates
        last_finding_count = len(finance_agent.findings)
        last_alert_count = len(finance_agent.alerts)
        last_esc_count = len(finance_agent.escalations)

        while True:
            await asyncio.sleep(2)

            # Status update
            await websocket.send_json({
                "type": "finance_status_update",
                "data": finance_agent.get_status(),
            })

            # New findings
            current_findings = len(finance_agent.findings)
            if current_findings > last_finding_count:
                new_findings = finance_agent.findings[last_finding_count:]
                for f in new_findings:
                    await websocket.send_json({
                        "type": "finance_finding",
                        "data": f.model_dump(mode="json"),
                    })
                last_finding_count = current_findings

            # New alerts
            current_alerts = len(finance_agent.alerts)
            if current_alerts > last_alert_count:
                new_alerts = finance_agent.alerts[last_alert_count:]
                for a in new_alerts:
                    await websocket.send_json({
                        "type": "finance_alert",
                        "data": a.model_dump(mode="json"),
                    })
                last_alert_count = current_alerts

            # New escalations
            current_esc = len(finance_agent.escalations)
            if current_esc > last_esc_count:
                new_esc = finance_agent.escalations[last_esc_count:]
                for e in new_esc:
                    await websocket.send_json({
                        "type": "finance_escalation",
                        "data": e.model_dump(mode="json"),
                    })
                last_esc_count = current_esc

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        api_logger.error(f"Finance WebSocket error: {e}")
        manager.disconnect(websocket)
