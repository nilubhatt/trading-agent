"""The trading desk: Nil's live dashboard and order ticket (paper only).

* ``orders``  desk orders: checked, queued under ``signals/desk/<day>/``, and carried out by the live
  runner through ``Engine.external_signal`` and the risk gate, like TradingView alerts.
* ``auth``    Google sign-in (ID token checked against Google's keys) and desk sessions.
* ``api``     the web app's HTTP API and static files, served from one Lambda function URL.
* ``live``    the read path: the runner's state, Alpaca's account, positions and quotes, put together
  for the screens.

The desk never sends anything to the broker itself and cannot change signed settings, loosen the
risk gate or reset a halt.
"""
