# Used-Car-Trading-Platform

毕设搞得个小东西，说实话简陋，不过都已经这样了，那我就想怎么发就怎么发了。这是个用Vue.js和Django搞出来的一个二手车交易小平台，有一个神经网络协同过滤算法。这算得上是「创新点」吗？不管了来都来了直接发。

## 怎么用

在frontend/文件夹中执行

```bash
npm i
```


在backend/文件夹中执行

```bash
python -m pip install -r requirements.txt
```

完成安装

不过核心库就3个：

- Django
- Pytorch
- cryptography（这玩意总感觉是Django没擦干净的勾子）

在frontend/文件夹中执行

```bash
npm run dev
```

在backend/文件夹中执行

```bash
python manage.py runserver
```

以启动服务器

执行

```bash
python manage.py train_recommender
```

则根据历史数据训练推荐模型

这我要提一嘴，当时为了方便起见改过数据库位置和用户名密码等信息，如果有需要在settings.py中修改。

后端部分用uv管理（因为前端npm已经很好用了），而我才疏学浅uv用的不是很熟悉。本来想搞成能直接用uv sync来安装依赖的，但是pytorch依赖确实不太好搞（我笨没搞明白），因为不可能所有机器都有cuda，但是如果机器能用cuda不用那就是卑鄙的浪费。所以最后还是用pip安装了。
