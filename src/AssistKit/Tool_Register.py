class Registry:
    def __init__(self, registrys:list[Registry] = []):
        self._tools: dict[str, function] = {}
        self._onStarts: list[function] = []
        self._attributes = {}

        self._SystemPromt_extensions:list[str] = []
        self._SystemPromt_liveExtensions:dict[str, str] = []

        for registry in registrys:
            self._tools     .update(registry._tools)
            self._onStarts  .extend(registry._onStarts)
            self._attributes.update(registry._attributes)

            self._SystemPromt_extensions    .extend(registry.SystemPromt_extensions[1:])
            self._SystemPromt_liveExtensions.update(registry.SystemPromt_liveExtensions)

    def addSystemPromtExtension(self, extension:str):
        self._SystemPromt_extensions.append(extension)

    def addSystemPromtLiveExtension(self, heading:str, content:str):
        self._SystemPromt_liveExtensions[heading] = content
    def delSystemPromtLiveExtension(self, heading:str):
        self._SystemPromt_liveExtensions.pop(heading:str)

    
    def register(self, level:int):
        def decorator(func):
            
            func.__doc__ = f"level = {level} | {func.__doc__}"
          
            self._tools[func.__name__] = func
          
            return func
        return decorator

    def onStart(self):
        def decorator(func):
            self._onStarts.append(func)
            return func
        return decorator

    
    def setAttributes(self **attributes):
        self._attributes.update(attributes)

    def getAttributes(self, name:str):
        try:
            return self._attributes[name]
        except KeyError:
            raise AttributeError(name=name, obj=self)

    # ===== User funcs =====
    def init(self):
        for func in self._onStarts:
            func(self)
    
    def getSystemPromtExtension(self) -> str:
        return "\n".join(self._SystemPromt_extensions)
    
    def getSystemPromtLiveExtension(self) -> str:
        return "\n".join(f"{k}\n{v}" for k, v in self._SystemPromt_liveExtensions.items())

    
    def ollamaParse(self) -> list[function]:
        return list(self._tools.values())

    def ollamaCall(self, messages, response):
        for call in response.message.tool_calls:
            func = self._tools.get(call.function.name)
            if not func: 
                messages.append({
                    "role": "tool",
                    "content": f"Error: Tool '{call.function.name}' not found.",
                    "tool_name": call.function.name,
                })
                continue

            try:
                result = func(registry=self, **call.function.arguments)
            except Exception as exc:
                result = f"Error executing tool '{call.function.name}': {exc}"

            messages.append({
                "role": "tool",
                "content": str(result),
                "tool_name": call.function.name,
            })

        return messages
