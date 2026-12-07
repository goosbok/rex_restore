# Rex Kimi Resume

Интеграция Kimi Code с Rex Session Restore. Каждое окно Rex восстанавливает свою Kimi-сессию по конкретному ID, а не последнюю сессию проекта через `--continue`.

## Как это работает

- **Kimi 2.9.0 и новее** сам сообщает Rex команду `kimi -r <id>` по протоколу OSC 7577. Дополнительный код в Kimi не нужен.
- **В более ранних версиях** отдельный hook `SessionStart` получает `session_id` и рабочую директорию, а `rex_resume.py` сообщает Rex команду `kimi-code --session <id>`.
- Правило `resume.trust.kimi` принимает оба формата и восстанавливает каждую сессию в своём окне.

Kimi называет процесс `kimi-code`, но native resume сообщает команду `kimi`. Поэтому в списке алиасов `kimi-code` должен идти первым:

```lua
command = { { "kimi-code", "kimi" }, { "-r", "--session" }, rex.match.uuid { prefix = "session_" } }
```

Несколько параллельных Kimi в одном проекте сохраняют независимые ID. Токен `OSC7577_TOKEN` не записывается в файлы и удаляется из окружения перед запуском дочерних процессов legacy-hook.

## Требования

- macOS для legacy-hook;
- Rex с поддержкой Program Resume Protocol;
- `kimi` доступен на `PATH`;
- `/usr/bin/python3` для legacy-hook.

## Установка для Kimi 2.9.0+

Объедините содержимое `init.lua` с `~/.config/rex/init.lua`, затем проверьте и примените конфигурацию:

```sh
rex config check
rex config reload
```

Менять запуск Kimi не требуется. Если работающий Kimi уже сообщил native resume-команду, после `rex config reload` запись станет доверенной.

## Установка для старых версий Kimi

Скопируйте hook:

```sh
install -d "$HOME/.kimi-code/hooks"
install -m 755 rex_resume.py "$HOME/.kimi-code/hooks/rex_resume.py"
```

Rex запускает команду под именем процесса `kimi-code`, а Homebrew устанавливает только `kimi`. Создайте совместимое имя, если его ещё нет:

```sh
mkdir -p "$HOME/.local/bin"
ln -s "$(command -v kimi)" "$HOME/.local/bin/kimi-code"
```

Добавьте в `~/.kimi-code/config.toml`:

```toml
[[hooks]]
event = "SessionStart"
command = '/usr/bin/python3 "$HOME/.kimi-code/hooks/rex_resume.py"'
timeout = 5
```

Затем установите правило Rex, как описано выше, и проверьте обе конфигурации:

```sh
kimi doctor config "$HOME/.kimi-code/config.toml"
rex config check
rex config reload
```

Kimi читает hook при запуске процесса. Уже работающие старые экземпляры нужно перезапустить через `kimi --session <id>`.

## Проверка

Запустите Kimi в окне Rex и отправьте первое сообщение. До первого сообщения старые версии Kimi могут не создавать сессию, поэтому `session_id` ещё не существует.

Из другого терминала проверьте сохранённую команду:

```sh
rex block call -b <block-id> program_resume_records
```

Для нужного окна должна быть запись с `trusted: true`, `rule: "kimi"` и одной из команд:

- `["kimi", "-r", "session_..."]` для native Kimi 2.9.0+;
- `["kimi-code", "--session", "session_..."]` для legacy-hook.

## Ограничения

- Legacy-hook поддерживает только macOS: поиск владельца и tty использует `ps` и имена `ttys<N>`.
- Пустой Kimi без созданной сессии не имеет ID и не может быть восстановлен как чат.
- Rex сохраняет ID сессии и рабочую директорию в своих snapshot-файлах.
