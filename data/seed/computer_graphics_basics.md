# 计算机图形学核心：从像素到渲染

## 渲染管线

```
顶点处理 → 图元装配 → 光栅化 → 片元处理 → 输出合并
```

## 坐标空间

```
局部空间 → 世界空间 → 观察空间 → 裁剪空间 → 屏幕空间
Model      World       View        Clip        Screen
```

变换矩阵：
- Model Matrix：物体位置旋转缩放
- View Matrix：相机位置朝向
- Projection Matrix：透视/正交投影

## 光照模型

| 模型 | 特点 |
|------|------|
| Phong | 环境光+漫反射+镜面反射 |
| Blinn-Phong | Phong 的优化版 |
| PBR | 物理基础渲染（现代标准） |
| Lambert | 纯漫反射 |

## 着色器

```glsl
// 顶点着色器
#version 330 core
layout (location = 0) in vec3 aPos;
uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

void main() {
    gl_Position = projection * view * model * vec4(aPos, 1.0);
}

// 片元着色器
#version 330 core
out vec4 FragColor;
void main() {
    FragColor = vec4(1.0, 0.5, 0.2, 1.0);  // 橙色
}
```

## 推荐学习路线
1. LearnOpenGL 教程
2. Real-Time Rendering (第四版)
3. Shadertoy 实践
