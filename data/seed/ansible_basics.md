# Ansible 核心：无 Agent 的自动化运维

## 为什么 Ansible
- 无需在被控端安装 Agent（SSH 即可）
- YAML playbook 可读性好
- 幂等性：多次执行结果一致

## Playbook 示例

```yaml
- name: Deploy web app
  hosts: webservers
  become: yes
  vars:
    app_port: 8000
  tasks:
    - name: Install Python
      apt:
        name: python3.11
        state: present

    - name: Copy app files
      copy:
        src: ./app/
        dest: /opt/app/

    - name: Start service
      systemd:
        name: app
        state: restarted
        enabled: yes
```

## 常用模块

| 模块 | 用途 |
|------|------|
| `apt/yum/pip` | 包管理 |
| `copy/template` | 文件分发 |
| `systemd/service` | 服务管理 |
| `docker_container` | Docker 管理 |
| `shell/command` | 执行命令 |
| `git` | 代码部署 |
