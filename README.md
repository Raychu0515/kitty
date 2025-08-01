# Hello Kitty 材料管理 PWA

一个基于Vue3的Hello Kitty主题材料管理移动端PWA应用。

## 功能特性

- 📱 移动端优化的响应式设计
- 🎨 Hello Kitty主题UI
- 📦 产品产能管理
- 🔧 材料库存管理  
- 🚚 在途物流跟踪
- 💾 PWA支持（离线使用、桌面安装）

## 快速开始

### 安装依赖
```bash
npm install
```

### 开发模式
```bash
npm run dev
```

### 构建生产版本
```bash
npm run build
```

### 预览生产版本
```bash
npm run preview
```

## 项目结构

```
├── src/
│   ├── App.vue          # 主应用组件
│   ├── main.js          # 应用入口
│   └── style.css        # 全局样式
├── index.html           # HTML模板
├── vite.config.js       # Vite配置
└── package.json         # 项目配置
```

## 技术栈

- Vue 3 (Composition API)
- Vite
- PWA (Progressive Web App)
- CSS Grid & Flexbox
- 移动端优化

## PWA功能

- 离线缓存
- 桌面安装
- 推送通知（可扩展）
- 后台同步（可扩展）

访问应用后，可以通过浏览器的"添加到主屏幕"功能将应用安装到桌面。 