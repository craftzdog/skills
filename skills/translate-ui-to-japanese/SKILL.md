---
name: translate-ui-to-japanese
description: Translate an app's user interface from English into natural Japanese, and review Japanese UI text that already exists. Use whenever the task involves Japanese localization or i18n of a product (menus, buttons, settings, dialogs, empty states, error messages, tooltips, message catalogs such as i18next JSON, .strings, .po or ARB files), adding a "ja" locale, fixing or polishing Japanese wording, or checking a layout that breaks in Japanese, even if the user only says "add Japanese" or "日本語化して". Not for translating articles, documentation or marketing copy.
---

# Translate a UI into Japanese

Japanese UI text reads as machine-made when it is a word-for-word copy of the English. The aim
is text a Japanese product team would have written themselves: short, consistent, and in the
words users already know from other apps.

## Before writing anything

1. **Collect the terms the product already uses.** Read the existing Japanese text first: the
   application menu, an older locale file, the website, the mobile app. Reuse its words exactly.
   Two words for one thing (「絞り込み」 here, 「フィルター」 there) is the most common defect.
2. **Check what similar apps call it.** For a concept with no settled word (a status, a mode, a
   feature name), look at the Japanese version of two or three well-known apps in the same
   field and follow the majority. Tell the user what you found and where.
3. **Keep a glossary as you go.** Record each decision (English term, Japanese term, who
   decided). When the user corrects a word, that is a glossary entry, not a one-off fix: apply
   it everywhere, including text that is already shipped and the tests that assert it.

## Wording

| Rule                                                                       | Write                              | Not                                  |
| -------------------------------------------------------------------------- | ---------------------------------- | ------------------------------------ |
| A button of only two kanji is too short to read as an action. Add 「する」 | 適用する, 保存する, 削除する       | 適用, 保存, 削除                     |
| A toggle names the thing it switches, because it also turns it off         | サイドバーの切り替え               | サイドバーに切り替え                 |
| A state that is still going on ends in 「中」                              | 進行中, 保留中, 選択中             | アクティブ, 保留                     |
| No space between Japanese and Latin letters or digits                      | AI連携, Inkdropを隠す, 1つ以上     | AI 連携, 1 つ以上                    |
| Full-width 「！」 and 「？」                                               | 削除しますか？この操作は…          | 削除しますか?この操作は…             |
| 「全て」 in kanji                                                          | 全てのノート                       | すべてのノート                       |
| Plain polite form about the user's own things                              | 使用中です                         | お使いです                           |
| A question about how the user feels is asked humbly                        | 気に入って頂けましたか？           | 気に入っていますか？                 |
| A one-sentence text has no closing 「。」                                  | おかえりなさい, 再起動が必要です   | おかえりなさい。, 再起動が必要です。 |
| An IT term for a thing or a role drops the final 「ー」                    | サーバ, ユーザ, フォルダ, ブラウザ | サーバー, ユーザー, フォルダー       |
| A time that has passed ends in 「前」, also in a compact form              | 5分前, 2時間前                     | 5分, 2時間                           |
| A date is written with 年, 月 and 日                                       | 2026年10月26日                     | 2026-10-26                           |

Notes on the table:

- **「する」 is for action buttons.** Menu items, headings, tabs, badges and status names stay
  as nouns (終了, 完了, 公式).
- **The 「。」 rule covers every one-sentence text**: descriptions, greetings, notices, validation
  and error messages. Keep 「。」 when a text has two or more sentences, so the reader can see
  where one ends, and in a paragraph of prose. A short greeting in two parts reads better joined:
  さようなら、どうぞお元気で.
- **A message placed inside another one must still read well without its 「。」.** When
  `{{message}}` is followed by more text, put a space after it.
- **A half-width `?` or `!` has no space after it**, so the next sentence runs into it.
  Full-width marks carry their own spacing.
- **Translate the meaning, not the word.** A short English label often needs one more word to
  be clear in Japanese, and a literal one often sounds foreign: "Sync" → データ同期,
  "Integrations" → 外部連携, "self-hosted server" → 自前のサーバ.
- **A common English word in a label becomes katakana**, also when Japanese developers write
  it in Latin letters among themselves: "Web development" → ウェブ開発, not Web開発.
- **A one-word noun often needs a second word to say what it is about**: "Publishing" →
  情報発信, not 発信.
- **Only IT terms lose the final 「ー」**, mostly English words in -er, -or and -ar: サーバ, ユーザ,
  プロバイダ, コンピュータ, インストーラ, ヘッダ, フィルタ. Everyday words keep it: メニュー, アバター,
  エラー, キー, コピー, プレビュー, サイドバー, ニュースレター. A 「ー」 inside a word always stays
  (サーバ, not サバ).
- **Change long vowel marks word by word, from a list**, never with a pattern that strips every
  final 「ー」: it would also turn メニュー into メニュ. List the katakana words that end in 「ー」
  first, sort them into the two groups, and ask about the ones you are not sure of.
- **Leave these in the original language:** product and brand names, names that come from
  plugins or user data, keyboard keys, code, and file formats.

These are defaults. The product's existing text and the user's word always win, so when one of
them disagrees with this table, follow it and add it to the glossary.

## Building the catalog

Japanese word order is the reverse of English in most sentences, and it has no plural forms.
Code that assembles English from pieces cannot be translated piece by piece.

- **One key holds one whole sentence.** Replace `"No " + status + " notes"` with a single
  message that has a placeholder: `No {{status}} notes` / `{{status}}のノートはありません`.
- **Inline elements go inside the message too.** A sentence with a link, a `<kbd>` or bold text
  in the middle becomes one message with tags (`<Trans>` in react-i18next, rich text in other
  libraries), so the translator can move the element: `Press <kbd>{{key}}</kbd> to create` /
  `<kbd>{{key}}</kbd>で作成`.
- **Translate a server's error by its code, not by its text.** The wording can change at any time.
  If the server sends only English text, propose a stable code next to the message, and show the
  server's message when the code is unknown.
- **Plurals:** English needs `_one` and `_other`; Japanese only `_other`, and it usually wants
  a counter word: `{{count}} notes` → `{{count}}件のノート`. The counter depends on the thing
  counted (件 for records and results, 個 for objects such as connected agents, 人 for
  people), so ask when you are not sure.
- **Dates and times come from a formatter that takes the language**, not from a pattern
  string: `Intl.DateTimeFormat` and `Intl.RelativeTimeFormat` already know both languages. A
  compact format the app builds itself ("5m") needs its own Japanese form (5分前).
- **Keep a list in the order the product gives it.** Sorting translated names puts katakana
  before kanji, which means nothing to a reader, and a sort with no locale changes with the
  user's system. Order by a key that is the same in every language.
- **Drop English-only spacing.** Non-breaking spaces and the space before an icon or a key are
  there for English. Japanese text needs none of them.
- **Lists of labels in code** (toolbar items, sort options, presets) should hold a message key,
  not an English label, so the label is looked up when it is shown.
- **Say what stays English and why**: text that belongs to another package, text built outside
  the UI layer, dates and numbers that need a formatter. List them in your report instead of
  leaving the user to find them.

## Translated content

Some of what a product ships is content, not interface: note templates, sample documents,
onboarding notes, email bodies. It is too long for a message catalog and is kept as one file per
language.

- **An item keeps one ID in every language.** Links, saved references and analytics point at
  the item, not at one translation of it.
- **An item with no translation yet falls back to the English one**, so a language can be
  translated piece by piece and nothing disappears from a list.
- **Names that label the content** (categories, section titles) are interface text. Put them
  in the message catalog, and derive the grouping from something language-free, such as the
  folder, instead of a name typed into each file.
- **Make the build fail on a mismatch**: a translation with no original, two files for one
  item, a language suffix nobody knows. A fallback to English hides a missing translation, so
  a check has to find it.
- **Everything that shows the content needs the language**, also the parts outside the UI: an
  HTTP or agent API, a background process, a search index.

## Layout

Japanese can wrap between any two characters, and labels are often narrower than the English
but taller per line. Look at the result in the running app, not only in the catalog.

- **A short label can break in the middle** (「詳細」 turning into 詳 / 細 in a squeezed row),
  which never happens to the one-word English label. Give such a label `white-space: nowrap`.
- **Punctuation can land at the start of a line** when it follows an element that does not
  break (an icon with a label, a badge). Put the 「、」 inside that element's text.
- **A long value can squeeze the text next to it.** In a row with a label, a description and the
  current value, a Japanese value is often longer than the English one ("Off at cursor" →
  カーソル位置ではオフ). Put the description on its own line at full width.
- **Check the narrow places:** sidebars, table headers, buttons side by side, tooltips, and the
  smallest window size.

## Checks before you report

1. Search the whole project for each term you changed, including menu files, tests and text
   that was translated earlier.
2. Add at least one test per area that renders in Japanese and asserts a translated string, so
   a missing key or a broken placeholder fails.
3. Run the app in Japanese and read each screen you touched. Say which screens you saw and
   which you did not.
4. Report the open wording questions (a term with two good candidates, a sentence you were
   unsure about) with your recommendation, so the user can decide in one pass.
