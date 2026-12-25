# ASPID tutorial

ASPID (АСПИД) is a text formatter for the BESM-6 computer. You type plain text and
add short commands, called **directives**. ASPID fills the lines, makes the margins
even, splits the text into pages and numbers them.

The sample text is from chapter I of
[«Тарас Бульба»](https://ru.wikisource.org/wiki/%D0%A2%D0%B0%D1%80%D0%B0%D1%81_%D0%91%D1%83%D0%BB%D1%8C%D0%B1%D0%B0_(%D0%93%D0%BE%D0%B3%D0%BE%D0%BB%D1%8C)/%D0%93%D0%BB%D0%B0%D0%B2%D0%B0_I)
by N. V. Gogol, shortened in places. All results below come from real runs; the files are in
[runs/tutorial/](../runs/tutorial/).

1. [First document](#1-first-document)
2. [Typing rules](#2-typing-rules)
3. [Paragraphs and margins](#3-paragraphs-and-margins)
4. [Lines](#4-lines)
5. [Bold text and special characters](#5-bold-text-and-special-characters)
6. [Tables and dotted lines](#6-tables-and-dotted-lines)
7. [Pages](#7-pages)
8. [Macros: your own directives](#8-macros-your-own-directives)
9. [Punched tape](#9-punched-tape)
10. [A complete page](#10-a-complete-page)
11. [Error messages](#11-error-messages)
12. [All directives](#12-all-directives)

## 1. First document

You need the [dubna](https://github.com/besm6/dubna) simulator. Save this as `first.dub`:

```
*name aspid
*library:22,23
*call aspid*d
Сыновья его только что слезли с коней. Это были два дюжие
молодца, еще смотревшие исподлобья, как недавно выпущенные
семинаристы.
%KP
*end file
```

You get:

<pre>
                              1

     СЫНОВЬЯ ЕГО ТОЛЬКО ЧТО СЛЕЗЛИ  С  КОНЕЙ.  <b>Э</b>ТО  БЫЛИ  ДВА
ДЮЖИЕ  МОЛОДЦА,  ЕЩЕ СМОТРЕВШИЕ ИСПОДЛОБЬЯ, КАК НЕДАВНО ВЫПУ-
ЩЕННЫЕ СЕМИНАРИСТЫ.
</pre>

Run it with `dubna first.dub`. The simulator also prints a header and some statistics around
the page. If there is no empty line below the page number, your `dubna` is older than December 2026:
it drops the empty lines, so `%БС` and `%П` seem not to work.

The first three lines start ASPID. Your text comes next. `%KP` ends the text and
`*end file` ends the job. **Do not forget `%KP`**: without it nothing is printed.

The other examples show only the part between `*call aspid*d` and `%KP`.

## 2. Typing rules

- A directive is `%`, a name, and sometimes a number: `%А5`. After it, put a
  space or the next directive: `%БС2 %А0` or `%БС2%А0`.
- Type names in capital letters. Text may be in small letters, but
  everything is printed in capitals.
- Keep each line **under 72 characters**. Anything after the 72nd is lost without warning.
- Line breaks and extra spaces in your text do not matter. ASPID makes its own lines.
- The first letter after `.`, `!` or `?` becomes **bold** by itself. The printer
  has no small letters, so bold stands for a capital.
- `?` is printed as `↑`, and `ё` as `Е`. Type `-` for a dash and `"` for quotes: `—`, `«` and `»` are lost.

At the start a line has 61 characters, a page has 50 lines, the first paragraph is indented by 5,
the right edge is even, and long words are hyphenated.

**About bold.** The old printer struck a bold letter three times. The simulator shows
this as extra lines with the same letters below. In this tutorial they are shown as real bold.

## 3. Paragraphs and margins

### `%А`n: new paragraph

Starts a new paragraph, indented by n characters. `%А0`, or just `%А`, means no indent.

```
%ДСК40 %А5
- Не смейся, не смейся, батьку! - сказал наконец старший из них.
%А5
- Смотри ты, какой пышный! А отчего ж бы не смеяться?
%А0
Без отступа: сыновья его только что слезли с коней.
```

You get:

<pre>
                   1

     - НЕ СМЕЙСЯ, НЕ СМЕЙСЯ,  БАТЬКУ!  -
СКАЗАЛ НАКОНЕЦ СТАРШИЙ ИЗ НИХ.
     - СМОТРИ ТЫ, КАКОЙ ПЫШНЫЙ! <b>А</b> ОТЧЕГО
Ж БЫ НЕ СМЕЯТЬСЯ↑
<b>Б</b>ЕЗ  ОТСТУПА:  СЫНОВЬЯ  ЕГО  ТОЛЬКО  ЧТО
СЛЕЗЛИ С КОНЕЙ.
</pre>

### `%СГ`n: left margin

Moves the text n characters to the right, until the next `%СГ`. `%СГ0` goes back.
Put a new paragraph right after it.

```
%ДСК40 %А0
Светлица была убрана во вкусе того времени.
%СГ10 %А0
На стенах - сабли, нагайки, сетки для птиц, невода и ружья.
%СГ0 %А0
Окна в светлице были маленькие.
```

You get:

<pre>
                   1

СВЕТЛИЦА БЫЛА УБРАНА ВО ВКУСЕ ТОГО  ВРЕ-
МЕНИ.
          <b>Н</b>А  СТЕНАХ  -  САБЛИ, НАГАЙКИ,
          СЕТКИ  ДЛЯ  ПТИЦ,   НЕВОДА   И
          РУЖЬЯ.
<b>О</b>КНА В СВЕТЛИЦЕ БЫЛИ МАЛЕНЬКИЕ.
</pre>

### `%ЛА`n: hanging paragraph

Starts a paragraph whose first line begins n characters to the **left** of the margin.
Good for lists. Set a margin with `%СГ` first. The `$` is a space that stays as it is,
see [section 5](#a-space-that-does-not-break-).

```
%ДСК40 %СГ4 %А0 %ЛА4
1)$$Сабли, нагайки, сетки для птиц, невода и ружья.
%ЛА4
2)$$Хитро обделанный рог для пороху, золотая уздечка на коня.
```

You get:

<pre>
                   1

1)  САБЛИ, НАГАЙКИ, СЕТКИ ДЛЯ ПТИЦ,  НЕ-
    ВОДА И РУЖЬЯ.
2)  ХИТРО ОБДЕЛАННЫЙ РОГ ДЛЯ ПОРОХУ, ЗО-
    ЛОТАЯ УЗДЕЧКА НА КОНЯ.
</pre>

## 4. Lines

### `%ДСК`n: line length

From 30 to 80 characters. Use **62 or less**: the printout has room for only
62, and the rest of a longer line is lost.

```
%ДСК30 %А0
Окна в светлице были маленькие, с круглыми тусклыми стеклами.
%ДСК50 %А0
Окна в светлице были маленькие, с круглыми тусклыми стеклами.
```

You get:

<pre>
              1

ОКНА В СВЕТЛИЦЕ  БЫЛИ  МАЛЕНЬ-
КИЕ, С КРУГЛЫМИ ТУСКЛЫМИ СТЕК-
ЛАМИ.
<b>О</b>КНА В СВЕТЛИЦЕ БЫЛИ МАЛЕНЬКИЕ, С КРУГЛЫМИ ТУСКЛЫ-
МИ СТЕКЛАМИ.
</pre>

### `%П`n: line spacing

`%П1` is normal, `%П2` leaves one empty line between lines, `%П3` leaves two.

```
%ДСК40 %П2 %А5
Крепкие, здоровые лица их были покрыты первым пухом волос,
которого еще не касалась бритва.
%П1
```

You get:

<pre>
                   1

     КРЕПКИЕ, ЗДОРОВЫЕ ЛИЦА ИХ БЫЛИ ПОК-

РЫТЫ ПЕРВЫМ ПУХОМ ВОЛОС, КОТОРОГО ЕЩЕ НЕ

КАСАЛАСЬ БРИТВА.
</pre>

### `%БС`n: empty lines

Leaves n empty lines. It does not end the paragraph, so add `%А` after it.

```
%ДСК40 %А0
- Как же хочешь ты со мною биться? разве на кулаки?
%БС2 %А0
- Да уж на чем бы то ни было.
```

You get:

<pre>
                   1

- КАК ЖЕ ХОЧЕШЬ ТЫ СО МНОЮ БИТЬСЯ↑ <b>Р</b>АЗВЕ
НА КУЛАКИ↑


- ДА УЖ НА ЧЕМ БЫ ТО НИ БЫЛО.
</pre>

### `%Ц`: centre

Puts the next line in the middle. Start a new paragraph after it.

```
%ДСК40 %Ц
Тарас Бульба
%Ц
Глава I
%А5
Бульба повел сыновей своих в светлицу.
```

You get:

<pre>
                   1

               ТАРАС БУЛЬБА
                 ГЛАВА I
     БУЛЬБА ПОВЕЛ СЫНОВЕЙ СВОИХ В  СВЕТ-
ЛИЦУ.
</pre>

### `%НВ` and `%В`: right edge

`%НВ` leaves the right edge uneven. `%В` makes it even again, by adding spaces between
words.

```
%ДСК40 %НВ %А0
Они были очень смущены таким приемом отца и стояли неподвижно,
потупив глаза в землю.
%БС1 %В %А0
Они были очень смущены таким приемом отца и стояли неподвижно,
потупив глаза в землю.
```

You get:

<pre>
                   1

ОНИ БЫЛИ ОЧЕНЬ СМУЩЕНЫ ТАКИМ ПРИЕМОМ
ОТЦА И СТОЯЛИ НЕПОДВИЖНО, ПОТУПИВ ГЛАЗА
В ЗЕМЛЮ.

<b>О</b>НИ БЫЛИ  ОЧЕНЬ  СМУЩЕНЫ  ТАКИМ  ПРИЕМОМ
ОТЦА  И СТОЯЛИ НЕПОДВИЖНО, ПОТУПИВ ГЛАЗА
В ЗЕМЛЮ.
</pre>

### `%НП` and `%РП`: hyphens

`%НП` stops splitting words at the end of a line. `%РП` allows it again.
Without splitting, wide gaps may appear.

```
%ДСК30 %НП %А0
Это были два дюжие молодца, еще смотревшие исподлобья,
как недавно выпущенные семинаристы.
%БС1 %РП %А0
Это были два дюжие молодца, еще смотревшие исподлобья,
как недавно выпущенные семинаристы.
```

You get:

<pre>
              1

ЭТО БЫЛИ  ДВА  ДЮЖИЕ  МОЛОДЦА,
ЕЩЕ СМОТРЕВШИЕ ИСПОДЛОБЬЯ, КАК
НЕДАВНО             ВЫПУЩЕННЫЕ
СЕМИНАРИСТЫ.

<b>Э</b>ТО БЫЛИ  ДВА  ДЮЖИЕ  МОЛОДЦА,
ЕЩЕ СМОТРЕВШИЕ ИСПОДЛОБЬЯ, КАК
НЕДАВНО  ВЫПУЩЕННЫЕ СЕМИНАРИС-
ТЫ.
</pre>

## 5. Bold text and special characters

### `%ПБ` and `%КПБ`: bold text

`%ПБ` begins bold text, `%КПБ` ends it.

```
%ДСК40 %А0
Там вам школа; %ПБ там только %КПБ наберетесь разуму.
```

You get:

<pre>
                   1

ТАМ ВАМ  ШКОЛА;  <b>ТАМ</b>  <b>ТОЛЬКО</b>  НАБЕРЕТЕСЬ
РАЗУМУ.
</pre>

### `&` and `>`: one letter

`&` makes the next letter bold; use it for names. `>` keeps the next letter plain; use it after a
full stop that does not end a sentence.

```
%ДСК40 %А0
Будьте здоровы, сынки: и ты, &Остап, и ты, &Андрий!
%А0
Козаки и пр. >козаки.
```

You get:

<pre>
                   1

БУДЬТЕ ЗДОРОВЫ, СЫНКИ: И  ТЫ,  <b>О</b>СТАП,  И
ТЫ, <b>А</b>НДРИЙ!
<b>К</b>ОЗАКИ И ПР. КОЗАКИ.
</pre>

### A space that does not break: `$`

ASPID never splits a line at `$` and never widens it. It is printed as a space.

```
%ДСК40 %А0
Ну,$сынки! прежде$всего$выпьем$горелки!
```

You get:

<pre>
                   1

НУ, СЫНКИ! <b>П</b>РЕЖДЕ ВСЕГО ВЫПЬЕМ ГОРЕЛКИ!
</pre>

### `%СК`, `%СПБ`, `%ССБ`, `%СНП`: other characters

If you need `%`, `&`, `>` or `$` in the text itself, choose other characters for these jobs.
Put a space between the name and the new character.

| Directive | Replaces | Job |
|---|---|---|
| `%СК` | `%` | begins a directive |
| `%СПБ` | `&` | next letter bold |
| `%ССБ` | `>` | next letter plain |
| `%СНП` | `$` | space that does not break |

After `%СК #` every directive begins with `#`, also the last one, `#KP`:

```
%СК # #СПБ + #ССБ = #СНП _
#ДСК40 #А0
И ты, +Остап, и ты, +Андрий! =добре,_сынку!
#KP
```

You get:

<pre>
                   1

И ТЫ, <b>О</b>СТАП, И ТЫ, <b>А</b>НДРИЙ! ДОБРЕ, СЫНКУ!
</pre>

## 6. Tables and dotted lines

### `%К` and `%КК$`: print as typed

Between `%К` and `%КК$` ASPID keeps your spaces and line breaks. Put `%К` alone on its line; this gives
one empty line above the table. Note the `$` after `%КК`: with a
space there you get an error message.

```
%ДСК40 %А0
На стенах:
%А0
%К
  сабли       3
  нагайки    12
  ружья       5
%КК$
%А0
Все было чисто.
```

You get:

<pre>
                   1

НА СТЕНАХ:

  САБЛИ       3
  НАГАЙКИ    12
  РУЖЬЯ       5
ВСЕ БЫЛО ЧИСТО.
</pre>

### `%ТАБ`n: repeat a character

Prints the character that follows n times. Put a space before that character.
Good for a table of contents or a ruled line.

```
%ДСК40 %А0
Глава I %ТАБ20 . 3
%А0
Глава II %ТАБ19 . 17
%А0 %ТАБ40 -
```

You get:

<pre>
                   1

ГЛАВА I....................3
ГЛАВА II...................17
----------------------------------------
</pre>

## 7. Pages

When there are several pages, the printer puts them side by side, two on a sheet.
Here they are shown one below the other.

### `%ДСЦ`n: page length

The number of lines on a page, without the page number. The examples use very short pages. `%ДСЦ50` is the
normal size.

```
%ДСК30 %ДСЦ4 %НВ %А0
Все было чисто, вымазано цветной глиною. На стенах - сабли,
нагайки, сетки для птиц, невода и ружья, хитро обделанный рог
для пороху.
```

You get:

<pre>
              1

ВСЕ БЫЛО ЧИСТО, ВЫМАЗАНО ЦВЕТ-
НОЙ ГЛИНОЮ. <b>Н</b>А СТЕНАХ - САБЛИ,
НАГАЙКИ, СЕТКИ ДЛЯ ПТИЦ, НЕВО-
ДА И РУЖЬЯ, ХИТРО ОБДЕЛАННЫЙ

- - - - - next page - - - - -

              2

РОГ ДЛЯ ПОРОХУ.
</pre>

### `%НОВСЦ`: new page

```
%ДСК30 %А0
Конец первой главы.
%НОВСЦ %А0
Начало второй главы.
```

You get:

<pre>
              1

КОНЕЦ ПЕРВОЙ ГЛАВЫ.

- - - - - next page - - - - -

              2

<b>Н</b>АЧАЛО ВТОРОЙ ГЛАВЫ.
</pre>

### `%ВС`n: keep lines together

Starts a new page if fewer than n lines are left on this one. Here the page has 4 lines and
3 are used, so the next paragraph moves to page 2 as a whole.

```
%ДСК30 %ДСЦ4 %НВ %А0
Все было чисто, вымазано цветной глиною. На стенах - сабли,
нагайки, сетки для птиц.
%ВС2 %А0
- Стойте, стойте! Дайте мне разглядеть вас хорошенько.
```

You get:

<pre>
              1

ВСЕ БЫЛО ЧИСТО, ВЫМАЗАНО ЦВЕТ-
НОЙ ГЛИНОЮ. <b>Н</b>А СТЕНАХ - САБЛИ,
НАГАЙКИ, СЕТКИ ДЛЯ ПТИЦ.

- - - - - next page - - - - -

              2

- СТОЙТЕ, СТОЙТЕ! <b>Д</b>АЙТЕ МНЕ
РАЗГЛЯДЕТЬ ВАС ХОРОШЕНЬКО.
</pre>

### `%НСЦ`n: page number

Sets the number of the page. Put it at the very beginning of the text.

```
%ДСК30 %НСЦ25 %А0
Эта страница имеет номер 25.
```

You get:

<pre>
              25

ЭТА СТРАНИЦА ИМЕЕТ НОМЕР 25.
</pre>

### `%ОНСЦ` and `%ВНСЦ`: page numbers off and on

Useful for a title page. Pages are still counted while the numbers are off.

```
%ДСК30 %ОНСЦ %А0
Титульный лист.
%ВНСЦ %НОВСЦ %А0
Сыновья его только что слезли с коней.
```

You get:

<pre>
ТИТУЛЬНЫЙ ЛИСТ.

- - - - - next page - - - - -

              2

<b>С</b>ЫНОВЬЯ ЕГО ТОЛЬКО ЧТО  СЛЕЗЛИ
С КОНЕЙ.
</pre>

### `%НСП`n and `%КСП`n: print only some pages

`%НСП` is the first page to print and `%КСП` the last. This text has four pages:

```
%ДСК30 %НСП2 %КСП3 %А0
Страница первая.
%НОВСЦ %А0
Страница вторая.
%НОВСЦ %А0
Страница третья.
%НОВСЦ %А0
Страница четвертая.
```

You get:

<pre>
              2

<b>С</b>ТРАНИЦА ВТОРАЯ.

- - - - - next page - - - - -

              3

<b>С</b>ТРАНИЦА ТРЕТЬЯ.
</pre>

### `%ЭКЗ`n: copies

Prints the text n times. For a long text, each group of four pages is repeated in turn, not the
whole document.

```
%ДСК30 %ЭКЗ2 %А0
Ну, давай на кулаки!
```

You get:

<pre>
              1

НУ, ДАВАЙ НА КУЛАКИ!

- - - - - next page - - - - -

              1

НУ, ДАВАЙ НА КУЛАКИ!
</pre>

## 8. Macros: your own directives

### `%МАКРО` and `%КОНМАК`

If you often use the same directives together, give them one name. Write
`%МАКРО`, the new name, the directives, and `%КОНМАК`. Then use the name like any other
directive.

Here `%ГЛ` begins a chapter title and `%ТЕКСТ` begins the text after it:

```
%ДСК40
%МАКРО ГЛ %А0 %БС1 %Ц %ПБ %КОНМАК
%МАКРО ТЕКСТ %КПБ %БС1 %А5 %КОНМАК
%ГЛ Глава I %ТЕКСТ
А поворотись-ка, сын!
%ГЛ Глава II %ТЕКСТ
Все три всадника ехали молчаливо.
```

You get:

<pre>
                   1

                 <b>ГЛАВА I</b>

     А ПОВОРОТИСЬ-КА, СЫН!

                 <b>ГЛАВА II</b>

     ВСЕ ТРИ ВСАДНИКА ЕХАЛИ МОЛЧАЛИВО.
</pre>

A macro holds directives only, not text. The name has up to 6 letters and no digits.
You can have 30 macros.

## 9. Punched tape

### `%FL` and `%ФЛ`

You can skip this section if you only want a printout.

Both directives print underlined letters instead of bold ones. `%FL` also punches the text on paper tape.
The tape has capital and small letters: bold letters become capitals, the rest
small. So mark each capital with `&`, unless it follows `.`, `!` or `?`.

In the plain system both stop with `ОТСУТСТВУЕТ PTCONS`, because one part of ASPID is
missing there. This repository has a replacement. Put your text, without the three starting lines, in a file. Do
not type `%FL`, the script adds it:

```
%ДСК50 %А0
&Тарас &Бульба
%А0
Будьте здоровы, сынки: и ты, &Остап, и ты, &Андрий!
%KP
```

If the file is `tape.txt`, run this from the top directory of the repository:

    python3 tools/lib22tape.py tape.txt out

The text read back from the tape is in `out/tape.txt`. Here `Будьте` had no `&`, so it begins
with a small letter:

```
 Тарас Бульба
 будьте здоровы, сынки: и ты, Остап, и ты, Андрий!
```

For `%ФЛ`, change `%FL` to `%ФЛ` in `out/tape.dub` and run `dubna out/tape.dub`.

## 10. A complete page

This uses most of what you have seen. The macro `%Р` begins a paragraph, so its indent can be
changed in one place.

```
%ДСК50
%МАКРО Р %А3 %КОНМАК
%А0 %Ц %ПБ Тарас Бульба %КПБ
%БС1 %Ц Глава I
%БС2 %Р
- А поворотись-ка, сын! Экой ты смешной какой! Что это на вас за
поповские подрясники? И эдак все ходят в академии? - Такими
словами встретил старый Бульба двух сыновей своих, учившихся
в киевской бурсе и приехавших домой к отцу.
%Р
Сыновья его только что слезли с коней. Это были два дюжие
молодца, еще смотревшие исподлобья, как недавно выпущенные
семинаристы. Крепкие, здоровые лица их были покрыты первым
пухом волос, которого еще не касалась бритва. Они были очень
смущены таким приемом отца и стояли неподвижно, потупив глаза
в землю.
%Р
- Стойте, стойте! Дайте мне разглядеть вас хорошенько, -
продолжал он, поворачивая их, - какие же длинные на вас свитки!
Экие свитки! Таких свиток еще и на свете не было.
%Р
- Не смейся, не смейся, батьку! - сказал наконец старший из них.
%Р
- Смотри ты, какой пышный! А отчего ж бы не смеяться?
```

You get:

<pre>
                        1

                    <b>ТАРАС БУЛЬБА</b>

                      ГЛАВА I


   - А ПОВОРОТИСЬ-КА, СЫН! <b>Э</b>КОЙ ТЫ СМЕШНОЙ  КАКОЙ!
<b>Ч</b>ТО ЭТО НА ВАС ЗА ПОПОВСКИЕ ПОДРЯСНИКИ↑ <b>И</b> ЭДАК ВСЕ
ХОДЯТ В АКАДЕМИИ↑ - ТАКИМИ СЛОВАМИ ВСТРЕТИЛ СТАРЫЙ
БУЛЬБА  ДВУХ  СЫНОВЕЙ  СВОИХ, УЧИВШИХСЯ В КИЕВСКОЙ
БУРСЕ И ПРИЕХАВШИХ ДОМОЙ К ОТЦУ.
   <b>С</b>ЫНОВЬЯ ЕГО ТОЛЬКО ЧТО СЛЕЗЛИ С КОНЕЙ. <b>Э</b>ТО БЫЛИ
ДВА ДЮЖИЕ МОЛОДЦА, ЕЩЕ СМОТРЕВШИЕ ИСПОДЛОБЬЯ,  КАК
НЕДАВНО  ВЫПУЩЕННЫЕ СЕМИНАРИСТЫ. <b>К</b>РЕПКИЕ, ЗДОРОВЫЕ
ЛИЦА ИХ БЫЛИ ПОКРЫТЫ ПЕРВЫМ ПУХОМ ВОЛОС,  КОТОРОГО
ЕЩЕ  НЕ  КАСАЛАСЬ  БРИТВА.  <b>О</b>НИ БЫЛИ ОЧЕНЬ СМУЩЕНЫ
ТАКИМ ПРИЕМОМ ОТЦА И  СТОЯЛИ  НЕПОДВИЖНО,  ПОТУПИВ
ГЛАЗА В ЗЕМЛЮ.
   -  СТОЙТЕ,  СТОЙТЕ!  <b>Д</b>АЙТЕ  МНЕ  РАЗГЛЯДЕТЬ ВАС
ХОРОШЕНЬКО, -  ПРОДОЛЖАЛ  ОН,  ПОВОРАЧИВАЯ  ИХ,  -
КАКИЕ ЖЕ ДЛИННЫЕ НА ВАС СВИТКИ! <b>Э</b>КИЕ СВИТКИ! <b>Т</b>АКИХ
СВИТОК ЕЩЕ И НА СВЕТЕ НЕ БЫЛО.
   -  НЕ СМЕЙСЯ, НЕ СМЕЙСЯ, БАТЬКУ! - СКАЗАЛ НАКО-
НЕЦ СТАРШИЙ ИЗ НИХ.
   - СМОТРИ ТЫ, КАКОЙ ПЫШНЫЙ! <b>А</b>  ОТЧЕГО  Ж  БЫ  НЕ
СМЕЯТЬСЯ↑
</pre>

## 11. Error messages

ASPID prints a message before the text, together with the line that caused it. Then it goes on.
Example:

```
%ДСК20 %А0
Ну, %ЖЖЖ давай на %П7 кулаки!
```

```
 ******     0HEKOP. ДCK
 %ДCK20 %A0
 ******     1HEKOP. KOM. HEKOP. ПPOП
 HY, %ЖЖЖ ДABAЙ HA %П7 KYЛAKИ!
```

The number is the line of your text, counted **from 0**. The letters look odd because
the machine used one code for Latin and Cyrillic letters of the same shape.

| Message | What is wrong |
|---|---|
| `НЕКОР. КОМ.` | no such directive, or no space after it |
| `НЕКОР. ДСК` | line length is not 30–80; the nearest limit is used |
| `НЕКОР. ПРОП` | line spacing is not 1–3; 1 is used |
| `ВЕЛИК АБЗАЦ` | the indent of `%А` is wider than the line |
| `ВЕЛИК СДВ ГР` | the margin of `%СГ` is too wide |
| `НЕКОР. ОТСТУП` | `%ЛА` goes past the left edge of the page |
| `ДЛИННОЕ СЛ.` | a word, or a `%ТАБ` line, is too long |
| `НЕКОР МАКРО` | mistake in a macro |
| `МНОГО МАКРО` | too many macros |

## 12. All directives

| Directive | What it does |
|---|---|
| `%А`n | new paragraph, indent n |
| `%ЛА`n | new paragraph, first line n to the left |
| `%СГ`n | left margin |
| `%ДСК`n | line length, 30–62 |
| `%П`n | line spacing, 1–3 |
| `%БС`n | n empty lines |
| `%Ц` | centre the line |
| `%В` / `%НВ` | even right edge on / off |
| `%РП` / `%НП` | hyphens on / off |
| `%ПБ` / `%КПБ` | bold begin / end |
| `%СК` c | directive character, normally `%` |
| `%СПБ` c | bold letter character, normally `&` |
| `%ССБ` c | plain letter character, normally `>` |
| `%СНП` c | space that does not break, normally `$` |
| `%К` / `%КК$` | print as typed, begin / end |
| `%ТАБ`n c | character c, n times |
| `%ДСЦ`n | page length |
| `%НОВСЦ` | new page |
| `%ВС`n | new page if fewer than n lines are left |
| `%НСЦ`n | page number |
| `%ОНСЦ` / `%ВНСЦ` | page numbers off / on |
| `%НСП`n / `%КСП`n | first / last page to print |
| `%ЭКЗ`n | number of copies |
| `%МАКРО` / `%КОНМАК` | macro begin / end |
| `%ФЛ` / `%FL` | underline / underline and punch a tape |
| `%KP` | end of the text |

ASPID also accepts `%ПВТ`, `%НПВТ`, `%ТД` and `%НО`, but they do nothing.
