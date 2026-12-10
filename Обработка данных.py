import pandas as pd

death=pd.read_csv('death.csv', sep=';', header=2, encoding='utf-8-sig') #Загружаем исходные данные
food=pd.read_csv('food.csv')


food=food.drop(['Классификатор единиц измерения (ОКЕИ)','Единица измерения','Период', '2024'], axis=1) #Очищаем от лишних столбцов и делаем списки столбцов в обоих таблицах индентичными
death=death[death['Тип поселения'] != 'w2:p_mest:13 сельское население']
death=death[death['Тип поселения'] != 'w2:p_mest:12 городское население']
food=food.rename(columns={food.columns[0]: 'Продукт/Причина'})
food=food.rename(columns={food.columns[1]: 'Регион'})
death=death.rename(columns={death.columns[0]: 'Регион'})
death=death.rename(columns={death.columns[1]: 'Продукт/Причина'})
death=death.drop(['Единица измерения', 'Период', 'Тип поселения'], axis=1)

cols=list(death.columns)
cols[0],cols[1]=cols[1],cols[0]
death=death[cols]


print(type(food))

table=pd.concat([food, death], ignore_index=True) #бъединяем две таблицы в одну
table=table.rename(columns={table.columns[1]: 'Регион'})
d={}

d={} #Создаём пустой словарь
           
death = death[death['Регион'].isin(food['Регион'])]

max_corr=-2
best_z=''
best_y=''
best_x=''
d={}
for z in death['Регион'].unique(): #Запускаем цикл для перебора всех причин смерти и продуктов питания в конкретном регионе
    for y in death['Продукт/Причина'].unique():
        for x in food['Продукт/Причина'].unique(): 
            table_x=table[(table['Продукт/Причина']==x)&(table['Регион']==z)]
            table_y=table[(table['Продукт/Причина']==y)&(table['Регион']==z)]
            
            if table_x.empty or table_y.empty: # (1) проверки на пустоту, количество точек и уникальность точек (чтобы не было констант)
                continue
            
            table_xy=pd.concat([table_x, table_y], ignore_index=True).T #Создаём один датасет для подсчёта корреляции
            table_xy=table_xy.dropna(axis=0)
            table_xy=table_xy.iloc[2:]
            
            if  z=='        60000000000 Ростовская область' and y=='121-129 Ишемическая болезнь сердца' and x=='w2:p_tovpr:176 Мясо и мясопродукты без субпродуктов II категории и жира-сырца':
                print(table_xy)
                print(1)
        

            if table_xy.shape[1]<2 or table_xy.shape[0]<7: #(1)
                continue
            
            table_xy.iloc[:, 1] = table_xy.iloc[:, 1].astype(str).str.replace(' ', '', regex=False)
            
            if table_xy.iloc[:,0].nunique()<=1 or table_xy.iloc[:,1].nunique()<=1: #(1)
                continue
            
            corr=table_xy.iloc[:,0].corr(table_xy.iloc[:,1]) #Считаем коэффициент коррелляции и заносим его в словарь
            d.setdefault(z,{}).setdefault(y,{})[x]=corr
          

print(type(d))

#Давайте найдём 10 лучших прямых и обратных корреляций среди всего словаря

flat=[(a,b,c,v) #(2)
      for a, bd in d.items()
      for b, cd in bd.items()
      for c, v in cd.items()]
top_max=sorted(flat, key=lambda t: t[3], reverse=True)[:5] #(2)
top_min=sorted(flat, key=lambda t: t[3])[:5] #(2)

#Также давайте найдём 10 регионов, где средняя прямая и обратная корреляция между разными продуктами питания и причинами смерти наибольшая)
sums = {a: sum(v for cd in bd.values() for v in cd.values()) #(3)
        for a, bd in d.items()}
region_max = sorted(sums.items(), key=lambda x: x[1], reverse=True)[:5] #(3)
region_min = sorted(sums.items(), key=lambda x: x[1])[:5] #(3)

print(top_max)
print(top_min)
print(region_max)
print(region_min)
