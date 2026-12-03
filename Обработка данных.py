import pandas as pd
death=pd.read_csv('death.csv', sep=';', header=2, encoding='utf-8-sig') 
food=pd.read_csv('food.csv')


food=food.drop(['Классификатор единиц измерения (ОКЕИ)','Единица измерения','Период', '2024'], axis=1)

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




table=pd.concat([food, death], ignore_index=True)
table=table.rename(columns={table.columns[1]: 'Регион'})
d={}

print(food['Продукт/Причина'].unique())
d={}
           
death = death[death['Регион'].isin(food['Регион'])]

max_corr=-2
best_z=''
best_y=''
best_x=''
d={}
for z in death['Регион'].unique():
    for y in death['Продукт/Причина'].unique():
        for x in food['Продукт/Причина'].unique(): 
            table_x=table[(table['Продукт/Причина']==x)&(table['Регион']==z)]
            table_y=table[(table['Продукт/Причина']==y)&(table['Регион']==z)]
            
            if table_x.empty or table_y.empty:
                continue
            
            table_xy=pd.concat([table_x, table_y], ignore_index=True).T
            table_xy=table_xy.dropna(axis=0)
            table_xy=table_xy.iloc[2:]
            
            if  z=='        60000000000 Ростовская область' and y=='121-129 Ишемическая болезнь сердца' and x=='w2:p_tovpr:176 Мясо и мясопродукты без субпродуктов II категории и жира-сырца':
                print(table_xy)
                print(1)
        

            if table_xy.shape[1]<2 or table_xy.shape[0]<7:
                continue
            
            table_xy.iloc[:, 1] = table_xy.iloc[:, 1].astype(str).str.replace(' ', '', regex=False)
            
            if table_xy.iloc[:,0].nunique()<=1 or table_xy.iloc[:,1].nunique()<=1:
                continue
            
            corr=table_xy.iloc[:,0].corr(table_xy.iloc[:,1])
            d.setdefault(z,{}).setdefault(y,{})[x]=corr
          

            if corr>max_corr:
                max_corr=corr
                best_z=z
                best_y=y
                best_x=x

print(max_corr)
print(best_z)
print(best_y)
print(best_x)
pr
