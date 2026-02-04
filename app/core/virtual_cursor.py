class VirtualCursor:
    def __init__(self, page):
        self.page = page
        self.cursor_element = None
        
    async def initialize(self):
        """Initialize the virtual cursor overlay"""
        await self.page.add_script_tag(
            content="""
            const cursor = document.createElement('div');
            cursor.style.position = 'fixed';
            cursor.style.width = '16px';
            cursor.style.height = '24px';
            cursor.style.background = 'url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 24'><path fill='%23000' d='M14 0H2v24h12V0z'/></svg>")';
            cursor.style.backgroundSize = 'contain';
            cursor.style.backgroundRepeat = 'no-repeat';
            cursor.style.backgroundPosition = 'center';
            cursor.style.pointerEvents = 'none';
            cursor.style.zIndex = '9999';
            document.body.appendChild(cursor);
            window.cursor = cursor;
            """
        )
        
    async def move_to(self, x: int, y: int):
        """Move cursor to specific coordinates"""
        await self.page.evaluate(f"window.cursor.style.left = '{x}px'; window.cursor.style.top = '{y}px';")
        
    async def click(self, x: int, y: int):
        """Animate click action"""
        await self.move_to(x, y)
        await self.page.evaluate("""
            const cursor = window.cursor;
            cursor.style.transform = 'scale(1.2)';
            setTimeout(() => {
                cursor.style.transform = 'scale(1)';
            }, 100);
        """)
        
    async def type(self, x: int, y: int, text: str):
        """Animate typing action"""
        await self.move_to(x, y)
        await self.page.evaluate(f"""
            const cursor = window.cursor;
            cursor.style.transform = 'scale(1.2)';
            setTimeout(() => {
                cursor.style.transform = 'scale(1)';
            }, 100);
        """)
