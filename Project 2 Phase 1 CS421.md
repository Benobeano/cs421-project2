**Project 2 Step 1 CS421:** 





**Step 1: Letter to Digit map (constant dictionary)** 



a fixed python dict L2D that maps letters to keypad digits (A-C = 2, ..., W-Z = 9)



* use this to convert any word into a T9 digit code
* cost O(1) per char



**Step 2: Hash map from digit code** 



code\_to\_words: str -> \[str]. For every word,  compute its T9 code and append the word into the bucket for its code.



* this structure allows for each lookup by digit sequence O(1) expected time—perfect for fixed patterns (10, 7, 3, 4 digits).
* Harder, non-necessary alternative: digit-trie (prefix tree) keyed by digits 2–9.



(we also keep the input phone num as a plain string and slice it to get area=D\[0:3] , exchange=D\[3:6], number = D\[6:10])



**How we solved it:** 



Given a 10-digit number (without leading 1), print a word representation if it exists, otherwise print 1-AREA-EXCHANGE-NUMBER. We try these fixed patterns in order:



Full 10-letter word:

If the 10 digits contain no 0/1 and code\_to\_words\[D] is non-empty, print 1-<WORD10> for each word (e.g., 2266762559 → 1-ABNORMALLY).



3 + 7 (area kept numeric, last 7 as a single word):

If the last 7 digits contain no 0/1 and code\_to\_words\[D\[3:10]] has words, print 1-<AREA>-<WORD7> (e.g., 2702637422 → 1-270-AMERICA).



3 + 3 + 4 (area numeric, last 7 as two words):

If both code\_to\_words\[D\[3:6]] and code\_to\_words\[D\[6:10]] are non-empty (and contain no 0/1), print all pairs 1-<AREA>-<WORD3>-<WORD4> (e.g., 6157862243 → 1-615-RUN-ACHE and 1-615-RUN-ACID).



Rules for 0/1:

Any chunk (10, 7, 3, or 4) that contains 0 or 1 cannot be mapped to letters and must stay numeric.



Fallback:

If none of the above prints anything, output the numeric form 1-AREA-EXCHANGE-NUMBER.





**Pseudocode:** 



QUERY(D):

&nbsp; if len(D) != 10 or not D.isdigit():

&nbsp;     print("Invalid phone number. Must be 10 digits."); return



&nbsp; area := D\[0:3]; ex := D\[3:6]; num := D\[6:10]; last7 := D\[3:10]

&nbsp; printed := false



&nbsp; // 1) full 10

&nbsp; if no01(D) and D in code\_to\_words:

&nbsp;     for w in code\_to\_words\[D]: print("1-" + w); printed = true



&nbsp; // 2) 7-digit (area numeric)

&nbsp; if no01(last7) and last7 in code\_to\_words:

&nbsp;     for w7 in code\_to\_words\[last7]: print("1-" + area + "-" + w7); printed = true



&nbsp; // 3) 3 + 4

&nbsp; if no01(ex) and ex in code\_to\_words and no01(num) and num in code\_to\_words:

&nbsp;     for w3 in code\_to\_words\[ex]:

&nbsp;       for w4 in code\_to\_words\[num]:

&nbsp;         print("1-" + area + "-" + w3 + "-" + w4); printed = true



&nbsp; // 4) only exchange

&nbsp; if not printed and no01(ex) and ex in code\_to\_words:

&nbsp;     for w3 in code\_to\_words\[ex]:

&nbsp;         print("1-" + area + "-" + w3 + "-" + num); printed = true



&nbsp; // 5) only number

&nbsp; if not printed and no01(num) and num in code\_to\_words:

&nbsp;     for w4 in code\_to\_words\[num]:

&nbsp;         print("1-" + area + "-" + ex + "-" + w4); printed = true



&nbsp; // 6) fallback

&nbsp; if not printed:

&nbsp;     print("1-" + area + "-" + ex + "-" + num)





**Complexity:** 



Let |D| be the num of words in the dictionary and 𝐿 the avg word length



* Build index: convert each word to its T9 code and insert into a bucket.

Time = Θ(|D|\*𝐿)

Space = Θ(|D|\*𝐿)



* Per query: we preform up to 4 hash lookups (10, 7, 3, 4) expecting O(1) for each, plus print matches. 



Tquery = Θ(1) + O(|W10|) + O(|W7|) + O(|W3| \* |W4|) + O(|W3|) + O(|W4|) 



**O(1) expected plus the amount we output**

