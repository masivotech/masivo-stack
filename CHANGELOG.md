# Changelog

What changed for people who use masivo-stack. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Added

- `masivo-write`: you can allow a bot to post one kind of text in one repo without asking each time. Merging always needs your yes.
- Tests that compare what an agent does without the skills, with an older copy and with a new one.
- `tests/replay.py`: ask something from your own past sessions again, with an old and a new version of the skills. It can list the ones you had to correct.

### Changed

- `masivo-plan`: asks the decisions that shape the plan first, at most five at a time and each with a recommendation. It writes the tasks after your answers.
- `masivo-review`: shorter reports. Each problem is said once, and what passed takes a few lines.
- `masivo-review`: gives no verdict if new commits arrive while it works.
- All skills: descriptions under 200 characters, so agents that cut long ones still see when to use each skill.

## Before 1 January 2027

The first nine skills, without version numbers. See the [commit history](https://github.com/masivotech/masivo-stack/commits/main).
