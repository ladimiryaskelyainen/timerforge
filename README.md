# timerforge

Write one small spec file and get a systemd service plus timer that you can drop into `/etc/systemd/system`.

```
python cli.py job.ini --out units/
```

```
units/dns-refresh.service
units/dns-refresh.timer
```

## Spec file

```ini
[job]
name = dns-refresh
description = Refresh DNS zone records
command = /usr/local/bin/dns-refresh --zone internal
schedule = *-*-* 03:30:00
user = dns
working_directory = /var/lib/dns
timeout = 600
persistent = true
```

## Generated service

```ini
[Unit]
Description=Refresh DNS zone records
After=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/dns-refresh --zone internal
TimeoutStartSec=600
User=dns
WorkingDirectory=/var/lib/dns
```

The timer gets the same base name, so `dns-refresh.timer` points at `dns-refresh.service`.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `spec` | required | path to the job spec file |
| `--out` | `units` | directory for generated units |
| `--dry-run` | off | print units instead of writing files |

Exit codes: `0` on success, `2` when the spec is missing, unreadable or invalid.

## How it works

- `spec.py` reads the `[job]` section and validates the name, command and schedule.
- `render.py` builds the unit text; every value has to fit on a single line.
- `cli.py` writes both files and prints their paths.

## Development

```
python -m unittest discover -s tests
```

## Limitations

- Only `Type=oneshot` services are generated.
- The output directory is created when missing, and existing units are overwritten.
- No `systemctl` calls are made, so reloading units stays a manual step.
