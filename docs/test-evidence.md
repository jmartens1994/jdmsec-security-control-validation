# Test evidence

Execute from repository root:

```bash
python -m unittest discover -s tests -v
python demo.py
```

The tests cover read authorization, denial of unauthorized transitions, minimum evidence, forbidden state skipping, separation of duties, audit tampering, duplicate IDs and unknown roles. The included screenshot captures output from the actual local demonstration run. The test result is valid for this repository revision only; it is not evidence of production deployment testing.
