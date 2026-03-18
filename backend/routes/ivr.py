from fastapi import APIRouter, Depends, HTTPException, Request

from backend.routes.complaints import create_complaint
from ivr.twilio_handler import handle_twilio_flow

router = APIRouter(tags=["ivr"])


def ivr_rate_limiter(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = __import__("time").time()
    state = getattr(ivr_rate_limiter, "state", {})
    history = [t for t in state.get(ip, []) if now - t < 60]
    if len(history) >= 30:
        raise HTTPException(status_code=429, detail="Too many IVR requests")
    history.append(now)
    state[ip] = history
    ivr_rate_limiter.state = state


@router.post("/ivr/call")
async def ivr_call(request: Request, _: None = Depends(ivr_rate_limiter)):
    payload = await request.form()
    ivr_data = handle_twilio_flow(dict(payload))

    result = await create_complaint(
        request=request,
        citizen_name=ivr_data["name"],
        phone=ivr_data["caller"],
        location=ivr_data["village"],
        latitude=None,
        longitude=None,
        category="Sanitation",
        description=f"{ivr_data['description']} (Issue age: {ivr_data['days_issue_exists']} days)",
        channel="Rural",
        village=ivr_data["village"],
        language=ivr_data["language"],
        image=None,
        _=None,
    )

    return {
        "message": "IVR complaint captured",
        "ticket": result,
        "language": ivr_data["language"],
    }
