from test17 import encode,from_edges,shuffle
import random,json
from pathlib import Path
rng=random.Random(770)
cases=[
 ('Камень','камень склон гранит', 'состоит_из 0 2;лежит_на 0 1','Минеральная структура и история вне записи.'),
 ('Камень без известных связей','камень','','Нет записанных сведений о связях. Это не свидетельство их отсутствия в мире.'),
 ('Падение','камень склон река момент_1 момент_2','положение 0 1 3;положение 0 2 4;раньше 3 4','Смена положения не определяет механизм или траекторию.'),
 ('Перекрытие воды','кран труба до после','открыт 0 2;закрыт 0 3;питает 0 1;раньше 2 3','Состояние крана само по себе не устанавливает расход.'),
 ('Несостоявшийся звонок','Дмитрий телефон интервал журнал','ждал 0 1 2;проверен 3 2;нет_записи_вызова 3 1 2','Отсутствие записи не гарантирует, что никто не звонил.'),
 ('Выбор','путник тропа_А тропа_Б развилка','доступно 0 1 3;доступно 0 2 3;выбрал 0 2 3','Альтернативы и действие не устанавливают метафизическую свободу.'),
 ('Обещание','А Б помощь завтра','обещал 0 1 2 3','Истинность обещания и его исполнение различаются.'),
 ('Обещание в обратном направлении','А Б помощь завтра','обещал 1 0 2 3','Перестановка участников меняет обязательство.'),
 ('Рассказ о боли','А врач боль рука','сообщил 0 1 2;локализация_по_рассказу 2 3','Передан отчёт о боли, не само ощущение.'),
 ('Осознанный сон','А эпизод сон','описывает 0 1;распознал_во_сне 0 1 2','По рассказу нельзя установить природу образов сна.'),
 ('Самонаблюдение','А момент','наблюдает 0 0 1','Совпадение двух ролей допускается.'),
 ('Совместное решение','совет решение голоса дата','принял 0 1 3;основание 1 2','Зафиксированное решение не обосновывает его справедливость.'),
 ('Пустая опись','','','Пустое описание не свидетельствует о возможности абсолютного небытия.')]
names=sorted({f.split()[0]for _,_,t,_ in cases for f in t.split(';')if f})
data=[]
for case,words,raw,limit in cases:
 labels=words.split()
 facts={(1+names.index(f.split()[0]),tuple(map(int,f.split()[1:])))for f in raw.split(';') if f}
 B,D,R,q=shuffle(encode(set(range(len(labels))),facts),rng)
 entities,roots,rel=from_edges(R|{(i,i)for i in B})
 # Name mapping is supplied at the interface; names are not inferred from graph topology.
 lookup={q[i]:w for i,w in enumerate(labels)}
 def show(facts,mapping):return sorted([[names[j-1]]+[mapping[i] for i in t]for j,t in facts])
 assert entities==set(lookup) and roots==D and show(facts,labels)==show(rel,lookup)
 data.append(dict(case=case,entities=lookup,source=show(facts,labels),decoded=show(rel,lookup),edges=sorted(R),B=sorted(B),D=sorted(D),limit=limit))
Path(__file__).with_name('scenes.json').write_text(json.dumps(dict(predicates=names,scenes=data),indent=1,ensure_ascii=False),encoding='utf8')
print(len(data),'named records verified with external vocabulary')
