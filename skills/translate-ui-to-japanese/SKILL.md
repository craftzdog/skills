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

| Rule                                                                       | Write                          | Not                      |
| -------------------------------------------------------------------------- | ------------------------------ | ------------------------ |
| A button of only two kanji is too short to read as an action. Add 「する」 | 適用する, 保存する, 削除する   | 適用, 保存, 削除         |
| A toggle names the thing it switches, because it also turns it off         | サイドバーの切り替え           | サイドバーに切り替え     |
| A state that is still going on ends in 「中」                              | 進行中, 保留中, 選択中         | アクティブ, 保留         |
| No space between Japanese and Latin letters or digits                      | AI連携, Inkdropを隠す, 1つ以上 | AI 連携, 1 つ以上        |
| Full-width 「！」 and 「？」                                               | 削除しますか？この操作は…      | 削除しますか?この操作は… |
| 「全て」 in kanji                                                          | 全てのノート                   | すべてのノート           |
| Plain polite form about the user's own things                              | 使用中です                     | お使いです               |
| A question about how the user feels is asked humbly                        | 気に入って頂けましたか？       | 気に入っていますか？     |
| A one-sentence description has no closing 「。」                           | 再起動が必要です               | 再起動が必要です。       |

Notes on the table:

- **「する」 is for action buttons.** Menu items, headings, tabs, badges and status names stay
  as nouns (終了, 完了, 公式).
- **Keep 「。」 when a text has two or more sentences**, so the reader can see where one ends.
- **A half-width `?` or `!` has no space after it**, so the next sentence runs into it.
  Full-width marks carry their own spacing.
- **Translate the meaning, not the word.** A short English label often needs one more word to
  be clear in Japanese, and a literal one often sounds foreign: "Sync" → データ同期,
  "Integrations" → 外部連携, "self-hosted server" → 自前のサーバー.
- **Katakana spelling follows the product**, one word at a time (エディタ but サーバー is fine
  if that is what the product uses). Do not normalise long vowel marks on your own.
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
- **Plurals:** English needs `_one` and `_other`; Japanese only `_other`, and it usually wants
  a counter word: `{{count}} notes` → `{{count}}件のノート`.
- **Drop English-only spacing.** Non-breaking spaces and the space before an icon or a key are
  there for English. Japanese text needs none of them.
- **Lists of labels in code** (toolbar items, sort options, presets) should hold a message key,
  not an English label, so the label is looked up when it is shown.
- **Say what stays English and why**: text that belongs to another package, text built outside
  the UI layer, dates and numbers that need a formatter. List them in your report instead of
  leaving the user to find them.

## Layout

Japanese can wrap between any two characters, and labels are often narrower than the English
but taller per line. Look at the result in the running app, not only in the catalog.

- **A short label can break in the middle** (「詳細」 turning into 詳 / 細 in a squeezed row),
  which never happens to the one-word English label. Give such a label `white-space: nowrap`.
- **Punctuation can land at the start of a line** when it follows an element that does not
  break (an icon with a label, a badge). Put the 「、」 inside that element's text.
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
