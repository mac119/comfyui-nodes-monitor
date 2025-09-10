# ComfyUI 架构图

## 整体架构图

```mermaid
graph TB
    subgraph "前端层 (Frontend Layer)"
        UI[Web UI界面]
        WS[WebSocket连接]
        API[REST API]
    end
    
    subgraph "服务器层 (Server Layer)"
        PS[PromptServer]
        PQ[PromptQueue]
        UM[UserManager]
        MFM[ModelFileManager]
        CNM[CustomNodeManager]
    end
    
    subgraph "执行引擎 (Execution Engine)"
        PE[PromptExecutor]
        EL[ExecutionList]
        CS[CacheSystem]
        V[Validator]
    end
    
    subgraph "节点系统 (Node System)"
        NC[Node Classes]
        CM[Class Mappings]
        IT[Input Types]
        RT[Return Types]
    end
    
    subgraph "模型管理 (Model Management)"
        MM[ModelManager]
        MP[ModelPatcher]
        ML[ModelLoader]
        MC[MemoryController]
    end
    
    subgraph "核心库 (Core Libraries)"
        SD[Stable Diffusion]
        CLIP[CLIP Models]
        VAE[VAE Models]
        CN[ControlNet]
    end
    
    subgraph "存储层 (Storage Layer)"
        FS[File System]
        DB[Database]
        CACHE[Cache Storage]
    end
    
    UI --> WS
    UI --> API
    WS --> PS
    API --> PS
    PS --> PQ
    PS --> UM
    PS --> MFM
    PS --> CNM
    
    PQ --> PE
    PE --> EL
    PE --> CS
    PE --> V
    
    EL --> NC
    NC --> CM
    NC --> IT
    NC --> RT
    
    NC --> MM
    MM --> MP
    MM --> ML
    MM --> MC
    
    MM --> SD
    MM --> CLIP
    MM --> VAE
    MM --> CN
    
    PS --> FS
    PS --> DB
    CS --> CACHE
```

## 数据流图

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as Web UI
    participant PS as PromptServer
    participant PQ as PromptQueue
    participant PE as PromptExecutor
    participant N as 节点系统
    participant M as 模型管理
    
    U->>UI: 创建节点图
    UI->>PS: 发送工作流JSON
    PS->>PQ: 加入执行队列
    PQ->>PE: 获取待执行任务
    
    loop 节点执行循环
        PE->>N: 获取下一个节点
        N->>M: 加载所需模型
        M-->>N: 返回模型实例
        N->>N: 执行节点逻辑
        N-->>PE: 返回执行结果
        PE->>PE: 更新缓存
    end
    
    PE-->>PS: 返回最终结果
    PS-->>UI: 通过WebSocket发送结果
    UI-->>U: 显示生成结果
```

## 节点执行流程图

```mermaid
flowchart TD
    A[接收工作流JSON] --> B[验证工作流]
    B --> C{验证通过?}
    C -->|否| D[返回错误信息]
    C -->|是| E[构建执行图]
    E --> F[拓扑排序]
    F --> G[初始化缓存]
    G --> H[开始执行循环]
    
    H --> I[获取可执行节点]
    I --> J{有可执行节点?}
    J -->|否| K[检查循环依赖]
    K --> L{有循环?}
    L -->|是| M[返回循环错误]
    L -->|否| N[执行完成]
    
    J -->|是| O[选择执行节点]
    O --> P[检查缓存]
    P --> Q{缓存命中?}
    Q -->|是| R[使用缓存结果]
    Q -->|否| S[执行节点]
    
    S --> T[加载模型]
    T --> U[执行节点函数]
    U --> V[保存结果到缓存]
    V --> W[更新执行状态]
    R --> W
    W --> H
    
    N --> X[返回执行结果]
```

## 模型管理架构

```mermaid
graph LR
    subgraph "模型加载流程"
        A[模型请求] --> B[检查已加载模型]
        B --> C{模型已加载?}
        C -->|是| D[返回现有模型]
        C -->|否| E[检查内存状态]
        E --> F[卸载不需要的模型]
        F --> G[加载新模型]
        G --> H[应用模型补丁]
        H --> I[返回模型实例]
    end
    
    subgraph "内存管理"
        J[VRAM状态检测]
        K[内存使用监控]
        L[智能卸载策略]
        M[模型压缩]
    end
    
    E --> J
    F --> K
    F --> L
    G --> M
```

## 缓存系统架构

```mermaid
graph TB
    subgraph "缓存类型"
        A[基础缓存 BasicCache]
        B[LRU缓存 LRUCache]
        C[依赖感知缓存 DependencyAwareCache]
        D[分层缓存 HierarchicalCache]
    end
    
    subgraph "缓存策略"
        E[节点输出缓存]
        F[UI状态缓存]
        G[对象缓存]
    end
    
    subgraph "缓存键生成"
        H[节点ID]
        I[输入签名]
        J[依赖关系]
    end
    
    A --> E
    B --> F
    C --> G
    D --> E
    
    H --> A
    I --> B
    J --> C
```
