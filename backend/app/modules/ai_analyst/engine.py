
from app.database.models import SecurityEvent
from app.modules.detection.engine import analyze_event
from app.modules.ml_engine.detector import analyze_network_event


def investigate_event(event_id, db):
    # Retrieve the original event
    event = db.query(SecurityEvent).filter(
        SecurityEvent.id == event_id
    ).first()

    if event is None:
        return None

    # Run the existing detection engine
    detection_result = analyze_event(event_id, db)

    # Run the machine learning model
    ml_result = analyze_network_event(event)

    findings = detection_result.get("findings", [])
    is_anomaly = ml_result["is_anomaly"]

    # Determine an overall risk level
    if event.severity.lower() == "critical":
        risk_level = "Critical"
    elif event.severity.lower() == "high" or is_anomaly:
        risk_level = "High"
    elif findings:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Generate observations
    observations = []

    if findings:
        for finding in findings:
            observations.append(str(finding))
    else:
        observations.append(
            "No rule-based detection findings were returned."
        )

    if is_anomaly:
        observations.append(
            "The machine learning model identified unusual network behavior."
        )
    else:
        observations.append(
            "The machine learning model did not identify an anomaly."
        )

    # Generate defensive recommendations
    recommendations = []

    if risk_level in ["Critical", "High"]:
        recommendations.extend([
            "Review the affected event and its source IP address.",
            "Check related security logs for additional suspicious activity.",
            "Escalate the event to a security analyst for investigation."
        ])
    elif risk_level == "Medium":
        recommendations.extend([
            "Review the detection findings.",
            "Monitor related events for repeated suspicious behavior."
        ])
    else:
        recommendations.extend([
            "Continue monitoring the event source.",
            "Review again if additional suspicious events appear."
        ])

    return {
        "event_id": event.id,
        "event_type": event.event_type,
        "source_ip": event.source_ip,
        "risk_level": risk_level,
        "analyst_summary": (
            f"Event {event.id} was investigated. "
            f"The assigned risk level is {risk_level}."
        ),
        "observations": observations,
        "detection_findings": findings,
        "machine_learning": ml_result,
        "recommendations": recommendations,
        "analysis_type": "Rule-based prototype"
    }
