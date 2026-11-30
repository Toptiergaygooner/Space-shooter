import pygame
from random import randint ,uniform
from os.path import join

#class
    
class Player(pygame.sprite.Sprite):
    def __init__(self,groups):
        super().__init__(groups)
        self.image = pygame.image.load(join('Image','player.png')).convert_alpha()
        self.rect = self.image.get_frect(center=(WindowWidth/2,WindowHeight/2))
        self.direction = pygame.Vector2()
        self.speed=500
        
        #Cool down
        self.can_shoot =True
        self.laser_shoot_time=0
        self.cool_down_duration =300

        #mask
        mask = pygame.mask.from_surface(self.image)
        mask_surf = mask.to_surface()
        #mask_surf.set_colorkey((0,0,0))
        #self.image = mask_surf


    def laser_timer(self):
        if not self.can_shoot:
            current_time=pygame.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.cool_down_duration:
                self.can_shoot=True
    def update(self,dt):
        keys = pygame.key.get_pressed()
        self.direction.x= int(keys[pygame.K_RIGHT]-keys[pygame.K_LEFT])
        self.direction.y= int(keys[pygame.K_DOWN]-keys[pygame.K_UP])
        player_direction = self.direction.normalize() if self.direction else self.direction
        self.rect.center+=player_direction*self.speed*dt
        recent_key=pygame.key.get_just_pressed()
        if recent_key[pygame.K_SPACE] and self.can_shoot:
            Laser(laser_surf,self.rect.midtop,(all_Sprite,laser_sprite))
            print('FIREEEE LasER')
            laser_sound.play()
            self.can_shoot=False
            self.laser_shoot_time=pygame.time.get_ticks()
        self.laser_timer()



class Star(pygame.sprite.Sprite):
    def __init__(self,groups,star_surf):
        super().__init__(groups)
        self.image = star_surf
        self.rect = self.image.get_frect(center=(randint(0,WindowWidth),randint(0,WindowHeight)))
        

class Laser(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom=pos)
       
    def update(self,dt):
        self.rect.centery -= 600*dt
        if self.rect.centery <0:
            self.kill()

class Meteor(pygame.sprite.Sprite):
    def __init__(self,groups,meteor_surf,pos):
        super().__init__(groups)
        current_time=pygame.time.get_ticks()
        self.original_surf = meteor_surf
        self.image = self.original_surf
        self.rect = self.image.get_frect(center=pos)
        self.start_time = pygame.time.get_ticks()
        self.life_time = 4000
        self.direction = pygame.Vector2(uniform(-0.5,0.5),1)
        self.speed = randint(400,500)
        self.rotation=0

    def update(self,dt):
        self.rect.center +=self.speed*self.direction*dt
        if (pygame.time.get_ticks()-self.start_time >=self.life_time):self.kill()

        self.rotation += randint(20,100)*dt
        self.image = pygame.transform.rotate(self.original_surf,self.rotation)
        self.rect = self.image.get_frect(center=self.rect.center)

class AnimatedExplosion(pygame.sprite.Sprite):
    def __init__(self,frame,pos,groups):
        super().__init__(groups)
        self.frame = frame
        self.frame_index = 0
        self.image = frame[0]
        self.rect = self.image.get_frect(center=pos)
    def update(self,dt):
        self.frame_index +=20*dt
        if self.frame_index <len(self.frame):
            self.image = self.frame[int(self.frame_index) % len(self.frame)]
        else:
            self.kill()

def colliusion():
    global run
    colliusion_sprite= pygame.sprite.spritecollide(player,meteor_sprite,True,pygame.sprite.collide_mask)
    if colliusion_sprite:
        damage_sound.play()
        run =False
    for laser in laser_sprite:
        collided_sprite = pygame.sprite.spritecollide(laser,meteor_sprite,True)
        if collided_sprite:
            laser.kill()
            AnimatedExplosion(explosion_frames,laser.rect.midtop,all_Sprite)
            explosion_sound.play()
        
def display_score():
    current_time = pygame.time.get_ticks()//200
    text_surf=font.render(str(current_time),True,(240,240,240))
    text_rect = text_surf.get_frect(midbottom=(WindowWidth/2,WindowHeight-50))
    inflate_rect = text_rect.inflate(20,20)
    pygame.draw.rect(display_surface,'white',inflate_rect.move(0,4),5,10)
    pygame.draw.line(display_surface,(240,240,240),(WindowWidth/2-15,WindowHeight-50-10),(WindowWidth/2+15,WindowHeight-50-10),4)
    display_surface.blit(text_surf,text_rect)
        
#set up
pygame.init()
pygame.display.set_caption('Game ahhh')
WindowWidth,WindowHeight = 1280,720
display_surface = pygame.display.set_mode((WindowWidth,WindowHeight))
run=True


#Sprite
all_Sprite =pygame.sprite.Group()
meteor_sprite=pygame.sprite.Group()
laser_sprite=pygame.sprite.Group()



"""
path = join('Image','player.png')
player_surf=pygame.image.load(path).convert_alpha()
player_rect=player_surf.get_frect(center=(WindowWidth/2,WindowHeight/2))
player_direction=pygame.math.Vector2()

"""

#star
star_surf=pygame.image.load(join('Image','star.png')).convert_alpha()
for i in range(20):
    Star(all_Sprite,star_surf)

#player
player = Player(all_Sprite)

#meteor
meteor_surf=pygame.image.load(join('Image','meteor.png')).convert_alpha()
explosion_sound = pygame.mixer.Sound(join('Audio','explosion.wav'))
damage_sound = pygame.mixer.Sound(join('Audio','damage.ogg'))
#meteor_rect=meteor_surf.get_frect(center=(WindowWidth/2,WindowHeight/2))

font = pygame.font.Font(join('Image','Font1.ttf'),40)
#laser
laser_surf=pygame.image.load(join('Image','laser.png')).convert_alpha()
laser_rect=laser_surf.get_frect(bottomleft=(20,WindowHeight-20))
laser_sound = pygame.mixer.Sound(join('Audio','laser.wav'))
laser_sound.set_volume(0.7)
#explosion
explosion_frames = [pygame.image.load(join('Image','Explosion',f"{i}.png")).convert_alpha() for i in range(21)]

game_music = pygame.mixer.Sound(join('Audio','game_music.wav'))
game_music.play(loops =-1)
game_music.set_volume(0.4)
#clock
clock = pygame.time.Clock()

#custom event ==> meteor event
meteor_event = pygame.event.custom_type()
pygame.time.set_timer(meteor_event,500)
while run:
    #clock.tick(24)
    dt = clock.tick()/1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run=False
        
        if event.type == meteor_event:
            x=randint(0,WindowWidth)
            y=randint(-200,-100)
            Meteor((all_Sprite,meteor_sprite),meteor_surf,(x,y))

    
        
    
    display_surface.fill('#3a2e3f')
    
    #input
    colliusion()
    all_Sprite.update(dt)
    
    all_Sprite.draw(display_surface)
    display_score()
    #draw test
    #pygame.draw.line(display_surface,'white',(0,0),player.rect.center,20)
    #pygame.draw.rect(display_surface,'red',player.rect,10)
    pygame.display.update()
    

pygame.quit()