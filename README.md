# Rex Kimi Resume

Интеграция Kimi Code с Rex Session Restore для macOS. Каждое окно Rex восстанавливает свою Kimi-сессию по конкретному ID, а не последнюю сессию проекта через `--continue`.

## Как это работает

1. Hook `SessionStart` Kimi получает `session_id` и рабочую директорию.
2. `rex_resume.py` отправляет Rex команду `kimi-code --session <id>` по протоколу OSC 7577.
3. Правило `resume.trust.kimi` разрешает Rex восстановить эту команду в том же окне.

Несколько параллельных Kimi в одном проекте сохраняют независимые ID. Токен `OSC7577_TOKEN` не записывается в файлы и удаляется из окружения перед запуском дочерних процессов.

## Требования

- macOS;
- Kimi Code CLI с поддержкой hooks;
- Rex с поддержкой Program Resume Protocol;
- `kimi` доступен на `PATH`;
- `/usr/bin/python3`.

## Установка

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

Объедините содержимое `init.lua` с `~/.config/rex/init.lua`, затем проверьте и примените конфигурацию:

```sh
kimi doctor config "$HOME/.kimi-code/config.toml"
rex config check
rex config reload
```

Kimi читает hook при запуске процесса. Уже работающие экземпляры нужно перезапустить через `kimi --session <id>`.

## Проверка

Запустите Kimi в окне Rex и отправьте первое сообщение. До первого сообщения Kimi может не создавать сессию и `session_id` ещё не существует.

Из другого терминала проверьте сохранённую команду:

```sh
rex block call -b <block-id> program_resume_records
```

Для нужного окна должна быть запись с `trusted: true`, `rule: "kimi"` и командой `["kimi-code", "--session", "session_..."]`.

## Ограничения

- Сейчас поддерживается только macOS: поиск владельца и tty использует `ps` и имена `ttys<N>`.
- Пустой Kimi без созданной сессии не имеет ID и не может быть восстановлен как чат.
- Rex сохраняет ID сессии и рабочую директорию в своих snapshot-файлах.
