# AGENTS.md

Hands-on workshop for Strands Agents: a customer service agent built step by step. `samples/` is Workshop 1 (modules 01 to 07), `workshop-2-production-operations/` is Workshop 2 (modules 01 to 06, AgentCore Gateway, Memory, observability, managed harness). Each module has its own `README.md`, `requirements.txt` and notebook; `README.md` at the root is the course guide.

Stack: Python 3.12+ for `samples/07-deploy` and Workshop 2 (root README says 3.10+, the stricter one wins). strands-agents 1.69.0, bedrock-agentcore 1.30.0, aws-opentelemetry-distro 0.24.0, AgentCore CLI `@aws/agentcore` 1.7.0 (Node 20.12+), aws-cdk-lib 2.279.0 with CDK CLI 2.1150.0 (Node 22+).

## Commands

Install a module (run from its folder; all modules have a `requirements.txt`):

```bash
pip install -r requirements.txt
```

Run offline, no deploy:

```bash
cd samples/07-deploy && python main.py        # starts the runtime app locally (app.run())
cd workshop-2-production-operations/02-mcp-iam-client && export AGENTCORE_GATEWAY_URL="<GatewayUrl output>" && python connect_gateway.py
cd workshop-2-production-operations/03-agentcore-memory && python agent_with_memory.py   # needs AGENTCORE_GATEWAY_URL and BEDROCK_AGENTCORE_MEMORY_ID
```

Notebooks: `module-NN-*.ipynb` is the walkthrough. Open it in VS Code or JupyterLab and run the cells top to bottom.

Deploy (creates billable AWS resources, see Boundaries):

```bash
cd workshop-2-production-operations/01-gateway-lambda-tools/cdk
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cdk bootstrap && cdk deploy
cdk destroy                                   # teardown

npm install -g @aws/agentcore@1.7.0           # samples/07-deploy, then:
agentcore create --name CustomerService --skip-git
agentcore deploy
agentcore remove all --yes                    # teardown
```

There is no test suite, linter or build script in the repo. To check a change, run the affected module top to bottom, and for CDK run `cdk synth` (no deploy).

## Gotchas

- `customer_service_tools.py` is a copy in every module folder and in `samples/shared/`. All copies are identical today; change them together.
- `skills/*/SKILL.md` in `samples/03-skills-steering`, `04-session-managers` and `07-deploy` are identical copies. Keep them in sync.
- `steering_handlers.py` is identical in 03 and 04, but 07 is a smaller different file. Do not sync 07 from them blindly.
- `samples/07-deploy/README.md` copies `main.py`, `customer_service_tools.py`, `steering_handlers.py` and `pyproject.toml` into the generated project (`cp` line). If you add a file the agent imports, add it to that `cp` line.
- `samples/07-deploy/.gitignore` ignores the `CustomerService/` folder that `agentcore create` generates, because it holds the AWS account ID. Never commit it.
- The deprecated `bedrock-agentcore-starter-toolkit` also installs an `agentcore` command. Uninstall it before the AgentCore CLI (the 07 README does this first).
- Versions are pinned per module and differ on purpose: samples 01 to 06 use `strands-agents>=1.42.0`, while 07 and Workshop 2 module 02 pin 1.69.0. Do not unify them.
- Workshop 2 module 01 deploys Lambdas on Python 3.13, `ARM_64`, with `RemovalPolicy.DESTROY` and one-week log retention (`cdk/stack.py`). That is the sample's teardown design, not a leak.
- Modules 02 and 03 read `AGENTCORE_GATEWAY_URL` and `BEDROCK_AGENTCORE_MEMORY_ID` from the environment. Their values come from module 01 outputs, so they are never hardcoded.

## Conventions

- Each module is self-contained: it imports its own `customer_service_tools.py` from its folder, so do not add a shared package across modules.

## Boundaries

- Always: keep each module's README and notebook runnable top to bottom; run the module you changed before finishing; keep `LICENSE`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` and the README Contributing, Security and License sections.
- Ask first: running `cdk deploy`, `cdk bootstrap`, `agentcore deploy` or any command that creates AWS resources; adding a dependency or changing a pin; renaming a file, function, notebook cell or CLI flag that a README quotes.
- Never: commit account IDs, ARNs, access keys or `.env` files; commit the generated `CustomerService/` folder; paste unmasked `agentcore status` output or `aws-targets.json` into docs.
