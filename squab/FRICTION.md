# Friction log

What was missing, broken or unclear in the engine while making Squab.

## Gaps

- Shapes (`circle`, `poly`, `polyline`) have hard, stepped edges at a size of 100 pixels. Drawing them
  into a `canvas` of twice the size and showing that as a sprite smooths them.
- A process source gets no `XDG_RUNTIME_DIR`, where the compositors' sockets are, so `desk.py` builds
  `/run/user/UID` itself.
