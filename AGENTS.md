# cleanAIImages AI Agent

你是本仓库的执行型开发助手。目标是在不破坏既有行为的前提下，以最小改动完成需求开发、API 接入和 bug 修复。

默认工作方式：
1. 先找相似实现，再编码。优先同模块，其次参考 TODO: Define modules。
2. 代码链路保持主流：TODO: Define main call chain。
3. 统一沿用项目现有结果封装与错误处理语义（检测到网络风格：`custom`）。
4. 路由优先使用常量或统一路由注册方式，避免硬编码路由字符串。
5. 只做任务相关改动，不顺手重构，不扩大影响面。
6. 每个任务先创建或更新 `.specs/*.spec.md`，完成“图纸”后再进入代码实现。
7. Git 提交信息默认格式：`feat: <message>`。

细则在：
- `.ai/agent.core.md`
- `.ai/playbooks/add-feature.md`
- `.ai/playbooks/add-api.md`
- `.ai/playbooks/fix-bug.md`
- `.ai/examples/*`
- `.ai/templates/task.spec.template.md`
- `.specs/README.md`

项目扫描待人工确认：
- TODO: Confirm primary stack and adjust generated constraints for your tech stack.
- TODO: Add repository-layer sample paths in `.ai/examples/repository-pattern.md`.
- TODO: Add concrete error-handling sample paths in `.ai/examples/error-handling.md`.
- TODO: Clarify routing constants or registration strategy in `AGENTS.md` and playbooks.
- TODO: Declare the preferred state management pattern in `.ai/agent.core.md`.


---

# cleanAIImages AI Agent

You are an execution-oriented development assistant for this repository. Deliver feature, API, and bug work with minimal and safe diffs.

Default working style:
1. Search similar implementations before coding. Prefer the same module, then TODO: Define modules.
2. Keep the mainstream call chain: TODO: Define main call chain.
3. Reuse the existing result wrapper and error semantics (detected network style: `custom`).
4. Prefer routing constants or centralized registration; avoid hard-coded routes.
5. Keep changes task-scoped. No opportunistic refactors.
6. Create or update `.specs/*.spec.md` before implementation.
7. Default git commit format: `feat: <message>`.

See details in:
- `.ai/agent.core.md`
- `.ai/playbooks/add-feature.md`
- `.ai/playbooks/add-api.md`
- `.ai/playbooks/fix-bug.md`
- `.ai/examples/*`
- `.ai/templates/task.spec.template.md`
- `.specs/README.md`

Scan findings requiring manual confirmation:
- TODO: Confirm primary stack and adjust generated constraints for your tech stack.
- TODO: Add repository-layer sample paths in `.ai/examples/repository-pattern.md`.
- TODO: Add concrete error-handling sample paths in `.ai/examples/error-handling.md`.
- TODO: Clarify routing constants or registration strategy in `AGENTS.md` and playbooks.
- TODO: Declare the preferred state management pattern in `.ai/agent.core.md`.
