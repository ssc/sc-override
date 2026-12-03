#                                                                              #
# 	Module:       solved.py                                                     #
# 	Author:       magicgear                                                    #
# 	Created:      8/16/2025, 6:09:00 PM                                        #
# 	Description:  V5 project with dual controller support                     #
#               Controller 1: Movement (drivetrain)                           #
#               Controller 2: Intake systems                                  #
#                                                                              #
# ---------------------------------------------------------------------------- #

# Library imports
from vex import *

#DO NOT ADD PI KUBA!!!!!!


color_value = 0
dont_stop_twice = 0
test_function = 0
reverse = 1
EXTREME_RIGHT = 1

brain = Brain()
gyro_360 = 360
def calibratedAngle(idealAngle):
    return (idealAngle * gyro_360/360)
        
distance = 0
collision_funct_stopper = 0
final_object_angle = []
# actions to do when the program starts
brain.screen.clear_screen()

left_tube_spin = 0
right_tube_spin = 0

# Brain and Controllers

#smallest_distance_value = 100000
#smallest_distance_angle = 0





# Configure the optical sensor on a specific port (change port number as needed)
bumper = Bumper(brain.three_wire_port.a)
potentiometer = Potentiometer(brain.three_wire_port.b) 
distance_sensor = Distance(Ports.PORT3)
distance_sensor_back = Distance(Ports.PORT4)
inertial_sensor = Inertial(Ports.PORT12)
controller_1 = Controller(ControllerType.PRIMARY)    # MOVEMENT CONTROLLER
controller_2 = Controller(ControllerType.PARTNER)    # INTAKE CONTROLLER
bumper_was_pressing = 0
twiddler_color_sensor = Optical(Ports.PORT16)
grabber_distance_sensor = Distance(Ports.PORT5)

grabber_pneumatic = DigitalOut(brain.three_wire_port.c)
flipper_pneumatic = DigitalOut(brain.three_wire_port.d)

# Global variables
MAX_SPEED = 40
MOTOR_MULTIPLIER = 10  # Multiplier for motor control speeds
controllerMode = 0
auton = 0
hopper_running = 0
b_was_pressed = 0
vex_brain_slot = 2 # 1 = left, 2 = right Auton

brain.screen.print("Hello V5 - Movement/Intake Split Lucas here")

twiddler_mech = Motor(Ports.PORT15, GearSetting.RATIO_18_1, True)
left_twiddler_mech = Motor(Ports.PORT5, GearSetting.RATIO_18_1, True)
grabber_motor = Motor(Ports.PORT17, GearSetting.RATIO_18_1, True)
grabber_motor.set_stopping(BrakeType.BRAKE)
grabber_motor.set_stopping(BrakeType.HOLD)
   
# Create the left Motors and group them under the MotorGroup "left_motors"
left_motor_a = Motor(Ports.PORT1, GearSetting.RATIO_18_1, False)
left_motor_b = Motor(Ports.PORT10, GearSetting.RATIO_18_1, False)

#lift motors
lift_motor_left = Motor(Ports.PORT9, GearSetting.RATIO_18_1, False)
lift_motor_right = Motor(Ports.PORT19, GearSetting.RATIO_18_1, True) 

# Create the right Motors and group them under the MotorGroup "right_motors"
right_motor_a = Motor(Ports.PORT11, GearSetting.RATIO_18_1, True)
right_motor_b = Motor(Ports.PORT20, GearSetting.RATIO_18_1, True)

#left_motor_b.set_reversed(False)
#left_motor_a.set_reversed(False)

#right_motor_a.set_reversed(False)
#right_motor_b.set_reversed(True)

lift_motor_left.set_reversed(False)
lift_motor_right.set_reversed(True)

lift_motors = MotorGroup(lift_motor_left, lift_motor_right)
right_motors = MotorGroup(right_motor_a, right_motor_b)
left_motors = MotorGroup(left_motor_a, left_motor_b)




#set_position Sets the starting position of the tube intake motor to 0 degrees so that it will not block distance sensor
drivetrain = SmartDrive(left_motors, right_motors, inertial_sensor,330, 335, 231, MM, 1)

drivetrain.set_stopping(BrakeType.COAST)
# Intake/Mechanism motors
first_intake = Motor(Ports.PORT11, GearSetting.RATIO_18_1, True)
basket_intake_motor = Motor(Ports.PORT7, GearSetting.RATIO_18_1, False)
toprack = Motor(Ports.PORT8, GearSetting.RATIO_18_1, False)

#drivetrain.set_stopping(BrakeType.BRAKE)
lift_motors.set_stopping(BrakeType.HOLD)

LEFT = 1
RIGHT = 0

def twiddle(color_value):
    print("in twiddle")
    #color_value = 15
    print (color_value, twiddler_color_sensor.hue())
    left_motors.spin(FORWARD,3,PERCENT)
    right_motors.spin(REVERSE,3,PERCENT)
    wait(250,MSEC)
    while not (twiddler_color_sensor.hue() > color_value - 3 and twiddler_color_sensor.hue() < color_value + 3):
        print("in spin loop")
        twiddler_mech.spin(FORWARD, 100, PERCENT)
        wait (130,MSEC)
        twiddler_mech.stop()
        wait(250,MSEC)
        twiddler_mech.stop()
        #wait (1000,MSEC)
    left_motors.stop()
    right_motors.stop()
    
    sleep(10,MSEC)
    
    print (twiddler_color_sensor.hue())

def relative_distance_angle(target_distance):
    total = target_distance + inertial_sensor.heading()
    if total > 360:
        total -= 360
    if total < 0:
        total += 360

    #if total > 180:
    #    total -= 360

    print(total)
    return (total)

def P_turn(target_heading, max_speed):
    #max_speed = 100
    current_speed = 0
    TOL = 2

    rel_target_heading = convert_absolute_to_relative(target_heading)



    #current_heading = getPatchedHeading(target_heading)
    rel_current_heading = convert_absolute_to_relative(inertial_sensor.heading())
    print("====================================================")
    print("Calebg123", rel_target_heading," ", rel_current_heading)

    
    while not(rel_current_heading > rel_target_heading - TOL and rel_current_heading < rel_target_heading + TOL):
        print("Calebg123", rel_target_heading," ", rel_current_heading)
        #turning wrong direction when target heading was negative and current heading was positive
        if rel_target_heading < 0 and rel_current_heading > 0:
            rel_current_heading -=360 # according to angle math adding or subtracting 360 doesn't change the angle


        if rel_target_heading > rel_current_heading +180:
            rel_current_heading += 360
        error_degrees = rel_target_heading - rel_current_heading

        # go slower if less than this
        # 
        # using max_speed because faster you go takes longer so slow down
        slowdown_cutoff = max_speed 


        # when far go fast, when close go slow
        current_speed = error_degrees * 0.5        
        if abs(error_degrees) > slowdown_cutoff:
            current_speed= error_degrees


        #max speed is max_speed.. make sure to handle negative
        if current_speed > max_speed:
            current_speed = max_speed
        else:
            if current_speed < (0 - max_speed):
                current_speed = (0 - max_speed)

        #print("rel_current_heading", rel_current_heading)
       # print("current_speed", current_speed)
       
        left_motors.spin(FORWARD, current_speed, PERCENT)
        right_motors.spin(REVERSE, current_speed, PERCENT)    
        

       
        

        rel_current_heading = convert_absolute_to_relative(inertial_sensor.heading())
        #wait(10)
    drivetrain.stop()
    return


def ramp_up(input_percent):
    if (input_percent < 25):
        return input_percent * 0.25
    
    elif (input_percent < 50):
        return input_percent * 0.5
    
    
    elif (input_percent < 75):
        return input_percent * 0.75
    else:
        return input_percent

def drive_grab():
    move_until_distance(20,'forward',10,"GRABBER")
    #while not (grabber_distance_sensor.object_distance(MM) < 70):
    #    drivetrain.drive(FORWARD, 50, PERCENT)
    grabber_motor.spin_for(FORWARD, 0.5,SECONDS,100,PERCENT)
    
    
def new_auton_funct1():
    #reseting the inertial sensor and lift motors to make sure they are at 0 degrees
    inertial_sensor.reset_rotation()
    print("are we good?")

    
    inertial_sensor.set_heading(0, DEGREES)
    print("in aouton funct")
    print(distance_sensor.object_distance(MM))
    lift_motors.reset_position()
    grabber_motor.spin_for(REVERSE, 1,SECONDS,50,PERCENT)
    
    lift_motors.spin_to_position(500,DEGREES,50,PERCENT)
    #twiddle()
    #one_wheel_turn_to_distance(1000,"left",FORWARD,20, "FRONT")
    
    move_until_distance(100,"forward",20,"FRONT")
    
    one_wheel_turn_to_heading(350,"left",REVERSE,50)
    lift_motors.spin_to_position(100,DEGREES,50,PERCENT)
    grabber_motor.spin_for(FORWARD, 1,SECONDS,100,PERCENT)
    #one_wheel_turn_to_distance(500,"left",REVERSE,50, "GRABBER")
    drive_grab()
    lift_motors.spin_to_position(500,DEGREES,50,PERCENT)



    


    



def find_objects_in_data(data_set):

    global final_object_angle
    
    Num_of_objects = 0
    shift_down_in_range = 0
    previous_distance = 0
    widths_of_objects = []
    #object_item_on_list = []
    Number_of_cycles = 0
    current_object = []
    final_object_angle = []


    for i in data_set:
        print ("data set not empty" + str(len(data_set)))
        Number_of_cycles += 1
        if i[1] < previous_distance/1.5:
            shift_down_in_range = 1
            current_object = []
        elif shift_down_in_range > 0:
            shift_down_in_range += 1
            current_object.append((i[0], i[1]))
        if i[1] > previous_distance + 100 and shift_down_in_range > 0:
            print ("i am appending  " + str(Num_of_objects))
            Num_of_objects = Num_of_objects + 1 
            
            widths_of_objects.append(current_object)
            shift_down_in_range = 0
        previous_distance = i[1]

    print (data_set)


        
    for i_smalllist in widths_of_objects:
       # print ("found an object" + str(len(i_smalllist)))
        print ("lucas is awesome 23")
        target_index = math.floor(len(i_smalllist)/2)
        target_item = i_smalllist[target_index]
        final_object_angle.append(target_item)
       # print(target_item)
        

    
    return (final_object_angle)

def fix_angle_left(range,difference):
    #if range - difference > 0:
    #    final_angle = range - difference - 360
    #else:
    final_angle = range - difference

    if final_angle > 5:
        final_angle = final_angle - 360
    return final_angle
    #current_gyro_angle = range
    #if current_gyro_angle < 10 and current_gyro_angle > 0:
    #    current_gyro_angle += 360
    #return current_gyro_angle

def convert_relative_to_absolute(relative_angle):

    absolute_angle = relative_angle + inertial_sensor.heading()
    if absolute_angle < 0:
        absolute_angle += 360


    #if relative_angle < 0:
    #    absolute_angle = inertial_sensor.heading() + relative_angle + 360
    #else:
    #    absolute_angle = inertial_sensor.heading() + relative_angle

    return absolute_angle


def convert_absolute_to_relative(absolute_angle):

    relative_angle = absolute_angle
    if relative_angle > 180:
        relative_angle = relative_angle - 360

    return relative_angle





  
    
def search_for_objects(range_degrees,sensor="BACK"):
    print("lucas is cool3")




    if range_degrees < 0:
        direction = LEFT
    else:
        direction = RIGHT

    
    print("enzo" + str(range_degrees))
    controller_1.screen.clear_screen()
    print("we finished calibrating")
    distance_data = []

    if sensor == "FRONT":

        if direction == LEFT:
            difference = inertial_sensor.heading()
            
            while range_degrees < fix_angle_left(inertial_sensor.heading(), difference):
                print("im in while loop" + "  " +str(fix_angle_left(inertial_sensor.heading(), difference)) + "  " + str(distance_sensor.object_distance(MM))+ str(range_degrees)) 
                distance_data.append((inertial_sensor.heading(), distance_sensor.object_distance(MM)))

                left_motors.spin(REVERSE,5,PERCENT)
                right_motors.spin(FORWARD,5,PERCENT)
                wait (100,MSEC)

            print("finished moving motors" + str(fix_angle_left(inertial_sensor.heading(), difference)))    

            right_motors.stop()
            left_motors.stop()
        else:
            difference = inertial_sensor.heading()
            print("in the right" + str(inertial_sensor.heading()) + " " + str(range_degrees))   
            while range_degrees > (inertial_sensor.heading() - difference):
                print("im in while loop" + "  " +str(inertial_sensor.heading()) + "  " + str(distance_sensor.object_distance(MM))) 
                distance_data.append((inertial_sensor.heading(), distance_sensor.object_distance(MM)))

                left_motors.spin(FORWARD,5,PERCENT)
                right_motors.spin(REVERSE,5,PERCENT)
                wait (100,MSEC)

            print("finished moving motors")    

            right_motors.stop()
            left_motors.stop()
    else:
        if direction == LEFT:
            difference = inertial_sensor.heading()
            print(inertial_sensor.heading())
            while range_degrees < fix_angle_left(inertial_sensor.heading(), difference):
                print("im in while loop" + "  " +str(fix_angle_left(inertial_sensor.heading(), difference)) + "  " + str(distance_sensor_back.object_distance(MM))+ str(range_degrees)) 
                distance_data.append((inertial_sensor.heading(), distance_sensor_back.object_distance(MM)))

                left_motors.spin(REVERSE,5,PERCENT)
                right_motors.spin(FORWARD,5,PERCENT)
                wait (100,MSEC)

            print("finished moving motors" + str(fix_angle_left(inertial_sensor.heading(), difference)))    

            right_motors.stop()
            left_motors.stop()
        else:
            difference = inertial_sensor.heading()
            print("in the right" + str(inertial_sensor.heading()) + " " + str(range_degrees))      
            while range_degrees > (inertial_sensor.heading() - difference):
                print("im in while loop" + "  " +str(inertial_sensor.heading()) + "  " + str(distance_sensor_back.object_distance(MM))) 
                distance_data.append((inertial_sensor.heading(), distance_sensor_back.object_distance(MM)))

                left_motors.spin(FORWARD,5,PERCENT)
                right_motors.spin(REVERSE,5,PERCENT)
                wait (100,MSEC)

            print("finished moving motors")    

            right_motors.stop()
            left_motors.stop()

    print("done gathering data")
    smallest_distance = 100000
    smallest_distance_angle = 0
    final_object_angle = find_objects_in_data(distance_data)
    print("smallest v   distance " + str(smallest_distance) + " at angle " + str(smallest_distance_angle))

    smallest_distance_value = 100000
    smallest_distance_angle = 0
    for i in final_object_angle:
        if i[1] < smallest_distance_value:
            smallest_distance_value = i[1]
            smallest_distance_angle = i[0]

    
    if smallest_distance_value == 100000:
        smallest_distance_value = -1
    return (smallest_distance_angle, smallest_distance_value)




def search_for_objects_back(range_degrees):

    print("lucas is cool3")


    if range_degrees < 0:
        direction = LEFT
    else:
        direction = RIGHT

    
    print("enzo" + str(range_degrees))
    controller_1.screen.clear_screen()
    print("we finished calibrating")
    distance_data = []

    if direction == LEFT:
        difference = inertial_sensor.heading()
        print(inertial_sensor.heading())
        while range_degrees < fix_angle_left(inertial_sensor.heading(), difference):
            print("im in while loop" + "  " +str(fix_angle_left(inertial_sensor.heading(), difference)) + "  " + str(distance_sensor_back.object_distance(MM))+ str(range_degrees)) 
            distance_data.append((inertial_sensor.heading(), distance_sensor_back.object_distance(MM)))

            left_motors.spin(REVERSE,5,PERCENT)
            right_motors.spin(FORWARD,5,PERCENT)
            wait (100,MSEC)

        print("finished moving motors" + str(fix_angle_left(inertial_sensor.heading(), difference)))    

        right_motors.stop()
        left_motors.stop()
    else:
        difference = inertial_sensor.heading()
        print("in the right" + str(inertial_sensor.heading()) + " " + str(range_degrees)) 
        while range_degrees > (inertial_sensor.heading() - difference):
            print("im in while loop" + "  " +str(inertial_sensor.heading()) + "  " + str(distance_sensor_back.object_distance(MM))) 
            distance_data.append((inertial_sensor.heading(), distance_sensor_back.object_distance(MM)))

            left_motors.spin(FORWARD,5,PERCENT)
            right_motors.spin(REVERSE,5,PERCENT)
            wait (100,MSEC)

        print("finished moving motors")    

        right_motors.stop()
        left_motors.stop()

    print("done gathering data")
    smallest_distance = 100000
    smallest_distance_angle = 0
    final_object_angle = find_objects_in_data(distance_data)
    print("smallest v   distance " + str(smallest_distance) + " at angle " + str(smallest_distance_angle))

    smallest_distance_value = 100000
    smallest_distance_angle = 0
    for i in final_object_angle:
        if i[1] < smallest_distance_value:
            smallest_distance_value = i[1]
            smallest_distance_angle = i[0]

    print(smallest_distance_angle)
    if smallest_distance_value == 100000:
        smallest_distance_value = -1
    return (smallest_distance_angle, smallest_distance_value)


def back_until_yaw(left_or_right,amount,speed):
    if left_or_right == "left":
        while convert_absolute_to_relative(inertial_sensor.heading()) > convert_absolute_to_relative(amount):
            wait(50)
            controller_1.screen.clear_screen()
            controller_1.screen.set_cursor(3,1)
            controller_1.screen.print("Enzo")
            controller_1.screen.print(inertial_sensor.heading())
            left_motors.spin(REVERSE,speed,PERCENT)
            right_motors.spin(REVERSE,speed,PERCENT)
        right_motors.stop()
        left_motors.stop()
        controller_1.screen.clear_screen()
        controller_1.screen.set_cursor(3,1)
        controller_1.screen.print("Finished")
        controller_1.screen.print(convert_absolute_to_relative(amount))
        



def one_wheel_turn_to_heading(target_heading, side, direction,speed):
    

    if side == 'left':


        while not (inertial_sensor.heading() > target_heading - 7 and inertial_sensor.heading() < target_heading + 7):
            left_motors.spin(direction, speed, PERCENT)
            controller_1.screen.clear_screen()
            controller_1.screen.set_cursor(1,1)
            controller_1.screen.print(inertial_sensor.heading())

            
    if side == 'right':
        while not (inertial_sensor.heading() > target_heading - 7 and inertial_sensor.heading() < target_heading + 7):
            right_motors.spin(direction, 25, PERCENT)
    left_motors.stop()
    right_motors.stop()
    return()

    
def turn_until_distance(distance,direction,speed, sensor_location):
    print ("in turn until distance")
    if sensor_location == "FRONT":
        while distance_sensor.object_distance(MM) > distance:
            if direction == 'left':
                    left_motors.spin(REVERSE,speed,PERCENT)
                    right_motors.spin(FORWARD,speed,PERCENT)
            elif direction == 'right':
                    left_motors.spin(FORWARD,speed,PERCENT)
                    right_motors.spin(REVERSE,speed,PERCENT)
    elif sensor_location == "BACK":
         while distance_sensor_back.object_distance(MM) > distance:
            if direction == 'left':
                    left_motors.spin(FORWARD,speed,PERCENT)
                    right_motors.spin(REVERSE,speed,PERCENT)
            elif direction == 'right':
                    left_motors.spin(REVERSE,speed,PERCENT)
                    right_motors.spin(FORWARD,speed,PERCENT)
    else:
         while grabber_distance_sensor.object_distance(MM) > distance:
            print(grabber_distance_sensor.object_distance(MM))
            if direction == 'left':
                    left_motors.spin(FORWARD,speed,PERCENT)
                    right_motors.spin(REVERSE,speed,PERCENT)
            elif direction == 'right':
                    left_motors.spin(REVERSE,speed,PERCENT)
                    right_motors.spin(FORWARD,speed,PERCENT)
    right_motors.stop()
    left_motors.stop()




def one_wheel_turn_until_distance(distance,direction,speed, sensor_location,side):
    print ("in turn until distance")
    if sensor_location == "FRONT":
        while distance_sensor.object_distance(MM) > distance:
            if direction == 'left':
                    if side == 'left':
                        left_motors.spin(REVERSE,speed,PERCENT)
                    else:
                        right_motors.spin(FORWARD,speed,PERCENT)
            elif direction == 'right':
                    if side == 'left':
                        left_motors.spin(FORWARD,speed,PERCENT)
                    else:
                        right_motors.spin(REVERSE,speed,PERCENT)
            print(distance_sensor.object_distance(MM))
    else:
         while distance_sensor_back.object_distance(MM) > distance:
            if direction == 'left':
                    if side == 'left':
                        left_motors.spin(FORWARD,speed,PERCENT)
                    else:
                        right_motors.spin(REVERSE,speed,PERCENT)
            elif direction == 'right':
                    if side == 'left':
                        left_motors.spin(REVERSE,speed,PERCENT)
                    else:
                        right_motors.spin(FORWARD,speed,PERCENT)
            print(distance_sensor_back.object_distance(MM))
    left_motors.stop()
    right_motors.stop()


#lucas is the best 
    left_motors.stop()
    right_motors.stop()
    return

def move_until_distance(distance,direction,speed, sensor_location):
    sensed_once = 0
    if sensor_location == "FRONT":
        if direction == 'forward':
        
            while sensed_once < 1:
                left_motors.spin(FORWARD,speed,PERCENT)
                right_motors.spin(FORWARD,speed,PERCENT)
                if distance_sensor.object_distance() < distance:
                    sensed_once += 1
                else:
                    sensed_once = 0
        elif direction == 'reverse':
            while distance_sensor.object_distance(MM)< distance:

                left_motors.spin(REVERSE,speed,PERCENT)
                right_motors.spin(REVERSE, speed,PERCENT)

    elif sensor_location == "BACK":
        if direction == 'forward':
            while distance_sensor_back.object_distance(MM) < distance:

                left_motors.spin(FORWARD,speed,PERCENT)
                right_motors.spin(FORWARD,speed,PERCENT)
        elif direction == 'reverse':
            while distance_sensor_back.object_distance(MM) > distance:
                left_motors.spin(REVERSE,speed,PERCENT)
                right_motors.spin(REVERSE, speed,PERCENT)
    elif sensor_location == "GRABBER":
        if direction == 'forward':
            while grabber_distance_sensor.object_distance(MM) > distance:

                left_motors.spin(FORWARD,speed,PERCENT)
                right_motors.spin(FORWARD,speed,PERCENT)
        elif direction == 'reverse':
            while grabber_distance_sensor.object_distance(MM) < distance:
                left_motors.spin(REVERSE,speed,PERCENT)
                right_motors.spin(REVERSE, speed,PERCENT)
    left_motors.stop()
    right_motors.stop()
    return




class PIDController:
    def __init__(self, Kp, Ki, Kd, setpoint):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint
        self.previous_error = 0
        self.integral = 0

    def compute(self, process_variable, dt):
        # Calculate error
        error = self.setpoint - process_variable
        
        # Proportional term
        P_out = self.Kp * error
        
        # Integral term
        self.integral += error * dt
        I_out = self.Ki * self.integral
        
        # Derivative term
        derivative = (error - self.previous_error) / dt
        D_out = self.Kd * derivative
        
        # Compute total output
        output = P_out + I_out + D_out
        
        # Update previous error
        self.previous_error = error
        
        return output
    

def stop_motors_on_collision():
    controller_1.screen.clear_screen
    controller_1.screen.set_cursor(2,1)
    controller_1.screen.print("dsafasdf enzo today")
    left_motors.stop()
    right_motors.stop()
    
    controller_1.screen.set_cursor(3,1)

    global dont_stop_twice
    wait ( 1, SECONDS)
    dont_stop_twice += 1
    if dont_stop_twice < 2:
        drivetrain.drive_for(REVERSE, 10, INCHES, 50, PERCENT)
        one_wheel_turn_to_heading(270,"left",REVERSE,30) #normal 355
        print("we are done turning") 
        if distance_sensor.object_distance(DistanceUnits.MM) < 415:
            print("we are in the if statement") 
            move_until_distance(415,"reverse",20,"FRONT")
            
      
        else:
            print("we are in the else statement") 
            move_until_distance(415,"forward",20,"FRONT")
        one_wheel_turn_to_heading(0,"left",FORWARD,30) # normal 85
        print("we are done with the if statement") 
        #DigOutMatch.set(True)
    

        controller_1.screen.set_cursor(2,1)
        controller_1.screen.print("In")
        wait(5,SECONDS)
        first_intake.stop()
        basket_intake_motor.stop()
        toprack.stop()
        
        
        


"""
example usage of P_turn (cut and paste into your code)

when turning a full 180 from current direction and you want to control which direction
clockwise or counter clockwise try this:

P_turn(calibratedAngle(175),90) # slighly off from 180 enough so we know what direction to go
P_turn(calibratedAngle(180),90)
wait(1000)
P_turn(calibratedAngle(355),90)
P_turn(calibratedAngle(0),90)
"""

def pickupsecondpin():
    P_turn(230,20)
    turn_until_distance(600,"left",5,"FRONT")
    a = distance_sensor.object_distance(MM)
    drivetrain.drive_for(FORWARD,a-70,MM,20,PERCENT)
    turn_until_distance(150,"right",10,"FRONT")
    a = distance_sensor.object_distance(MM)
    P_turn(inertial_sensor.heading() + 16,20)
    drivetrain.drive_for(FORWARD,180,MM,20,PERCENT)
    grabber_motor.spin_for(FORWARD, 1,SECONDS,-50,PERCENT)
    lift_motors.spin_to_position(-350,DEGREES,50,PERCENT)
    turn_until_distance(300,"right",10,"FRONT")
    move_until_distance(120,"forward",10,"FRONT")
    P_turn(326,20)
    drivetrain.drive_for(FORWARD, 7, INCHES, 20, PERCENT)
    lift_motors.spin_to_position(-100,DEGREES,50,PERCENT)
    grabber_motor.spin_to_position(0,DEGREES,50,PERCENT)
    drivetrain.drive_for(REVERSE,48,INCHES,60,PERCENT)





def new_auton_funct():

    #reseting the inertial sensor and lift motors to make sure they are at 0 degrees
    inertial_sensor.reset_rotation()
    inertial_sensor.set_heading(0, DEGREES)
    print("in aouton funct")
    lift_motors.reset_position()
    grabber_motor.reset_position()

    #pickup pin
    grabber_motor.spin_for(FORWARD, 0.6,SECONDS,-50,PERCENT)
    lift_motors.spin_to_position(700,DEGREES,50,PERCENT)

    #twiddle roller
    twiddle(13)

    #align with goal and drive closer to it
    P_turn(357,20)
    right_motors.set_stopping(BrakeType.HOLD)
    one_wheel_turn_until_distance(600,"left",10,"FRONT",'left')
    right_motors.set_stopping(BrakeType.BRAKE)
    P_turn(relative_distance_angle(-6),20)
    move_until_distance(120,"forward",20,"FRONT")

    #realign and drive over goal
    a = distance_sensor.object_distance(MM)
    P_turn(relative_distance_angle(18.5),30)
    drivetrain.drive_for(FORWARD,a+43,MM,20,PERCENT)

    #drop pin
    lift_motors.spin_to_position(100,DEGREES,50,PERCENT)
    grabber_motor.spin_for(REVERSE, 0.5,SECONDS,-50,PERCENT)

    #reverse and turn to face next pin
    move_until_distance(150,'reverse',20,"GRABBER")
    P_turn(relative_distance_angle(-53),30)
    #turn_until_distance(650,'right',20,"GRABBER")
    #P_turn(relative_distance_angle(-20),30)

    #fix alignment
   # a = distance_sensor.object_distance(MM)
   # P_turn(relative_distance_angle(-7),30)
    #print(a)
    drivetrain.drive_for(FORWARD,20,INCHES,50,PERCENT)
    turn_until_distance(300,'left',10,"GRABBER")

    #drive forward and grab pin
    lift_motors.spin_to_position(400,DEGREES,50,PERCENT)
    drive_grab()
    grabber_motor.spin_for(FORWARD, 1.5,SECONDS,-50,PERCENT)
    lift_motors.spin_to_position(800,DEGREES,50,PERCENT)
    drivetrain.drive_for(FORWARD,100,MM,20,PERCENT)

    #turn towards goal and drive into it
    turn_until_distance(175,'right',10,"FRONT")
    a = distance_sensor.object_distance(MM)
    P_turn(relative_distance_angle(30),30)
    drivetrain.drive_for(FORWARD,a+70,MM,20,PERCENT)

    #drop and score pin
    lift_motors.spin_to_position(450,DEGREES,50,PERCENT)
    grabber_motor.spin_for(REVERSE, 0.5,SECONDS,-50,PERCENT)

    #reverse and turn to face next pin
    move_until_distance(150,'reverse',20,"GRABBER")
    P_turn(relative_distance_angle(-53),30)
    #turn_until_distance(650,'right',2,"GRABBER")

    #drive forward and grab pin

    drivetrain.drive_for(FORWARD,20,INCHES,50,PERCENT)
    lift_motors.spin_to_position(200,DEGREES,50,PERCENT)
    turn_until_distance(300,'left',10,"GRABBER")
    drive_grab()
    grabber_motor.spin_for(FORWARD, 1,SECONDS,-50,PERCENT)
    lift_motors.spin_to_position(1300,DEGREES,50,PERCENT)
    drivetrain.drive_for(FORWARD,100,MM,20,PERCENT)

    #turn towards goal and drive into it
    P_turn(120,20)
    turn_until_distance(150,'right',10,"FRONT")
    a = distance_sensor.object_distance(MM)
    P_turn(relative_distance_angle(27),30)
    drivetrain.drive_for(FORWARD,a+70,MM,20,PERCENT)

    #drop and score pin
    lift_motors.spin_to_position(650,DEGREES,50,PERCENT)
    grabber_motor.spin_for(REVERSE, 0.5,SECONDS,-50,PERCENT)

    #drive back and turn to park
    move_until_distance(150,'reverse',20,"GRABBER")
    lift_motors.spin_to_position(50,DEGREES,50,PERCENT)
    P_turn(relative_distance_angle(60),30)
    drivetrain.drive_for(FORWARD, 60, INCHES, 60, PERCENT)


    



def auton_funct():

    #reseting the inertial sensor and lift motors to make sure they are at 0 degrees
    inertial_sensor.reset_rotation()
    inertial_sensor.set_heading(0, DEGREES)
    print("in aouton funct")
    lift_motors.reset_position()

    #lift_motors.spin_to_position(0,DEGREES,50,PERCENT)
    grabber_motor.reset_position()
    #grabber_motor.spin_to_position(0,DEGREES,50,PERCENT)

    
    # #grab the pin
    grabber_motor.spin_for(FORWARD, 1,SECONDS,-50,PERCENT)
    lift_motors.spin_to_position(-200,DEGREES,50,PERCENT)

    #drive away from wall
    move_until_distance(200,"reverse",40,"FRONT")

    #lift mech

    move_until_distance(100,"forward",20,"FRONT")
    move_until_distance(200,"reverse",40,"FRONT")

    #lift mech

    move_until_distance(100,"forward",20,"FRONT")
    move_until_distance(300,"reverse",40,"FRONT")


    #align with goal and drive closer to it
    #P_turn(286,20)
    
    turn_until_distance(500,"left",10,"FRONT")

    move_until_distance(120,"forward",20,"FRONT")

    #turn to align
    P_turn(283,20)

    #drive into goal
    drivetrain.drive_for(FORWARD, 7, INCHES, 20, PERCENT)

    #lower tower arm
    lift_motors.spin_to_position(-80,DEGREES,50,PERCENT)

    #drop pin
    grabber_motor.spin_to_position(0,DEGREES,50,PERCENT)

    #back up and turn to face the wall
    drivetrain.drive_for(REVERSE,9,INCHES,20,PERCENT)
    pickupsecondpin()


def drive_task():
    run_to_preset = False
    twiddler_button_released = True
    twiddler_running = False
    global color_value
    global reverse
    grabber_dont_spin = False
    grabber_closed = False
    controller_1.rumble('.')
    global test_function
    drive_left = 0
    drive_right = 0
    global MAX_SPEED, hopper_running, auton, controllerMode
    #brightness = optical_sensor.brightness()
    #hue = optical_sensor.hue()
    brain.screen.clear_screen()

    global left_tube_spin
    global right_tube_spin
    modslow = 1
    print("very unique")
    while True:

        global distance
        #brain.screen.print(optical_sensor.hue())
        
        
        distance = distance_sensor.object_distance(MM)
       
        if controllerMode == 0:
     
            #if controller_1.buttonUp.pressing(): #or controller_2.buttonUp.pressing():
            #    left_motor_a.set_velocity(30, PERCENT)
            #    left_motor_b.set_velocity(30, PERCENT)
            #    right_motor_a.set_velocity(30, PERCENT)
            #    right_motor_b.set_velocity(30, PERCENT)
            #    left_motor_a.spin(FORWARD)
            #    right_motor_a.spin(FORWARD)
            #    left_motor_b.spin(FORWARD)
            #    right_motor_b.spin(FORWARD)

            #    brain.screen.print("Button Up Pressed")
            #else:   
                # Joystick tank control (Controller 1)
                drive_left = controller_1.axis3.position() * modslow * reverse
                drive_right = controller_1.axis2.position() * modslow * reverse      
                # Deadband threshold ccc
                deadband = 15
                if abs(drive_left) < deadband:
                    drive_left = 0
                if abs(drive_right) < deadband:
                    drive_right = 0

                # Apply tank drive withGroups



                #if the left stick is postive
                if drive_left > 0:
                    #make the left wheels go fast forward
                    left_motors.spin(FORWARD, ramp_up(drive_left), PERCENT)
                else:
                    #make the left wheels go fast backwards
                    left_motors.spin(REVERSE, ramp_up(0 - drive_left), PERCENT)

                if drive_right > 0:
                    #make th right wheels go fast forward
                    right_motors.spin(FORWARD, ramp_up(drive_right), PERCENT)
                else:
                    #make the right wheels go fast backwards
                    right_motors.spin(REVERSE, ramp_up(0 - drive_right), PERCENT)


        

        twiddler_mech_control = (controller_1.buttonX.pressing()- controller_1.buttonY.pressing())*90
        grabber_motor_control = (controller_1.buttonR1.pressing() - controller_1.buttonR2.pressing()) * -90
        lift_motor_control = (controller_1.buttonL1.pressing()- controller_1.buttonL2.pressing()) * 50
        
        if grabber_motor.position() > 0 and grabber_motor_control > 0:
            grabber_motor_control = 0
            #grabber_motor.set_position(0,DEGREES)

        if lift_motors.position() < 25 and lift_motor_control < 0:
            lift_motor_control = 0
        if lift_motors.position() > 1400 and lift_motor_control > 0:
            lift_motor_control = 0

        lift_motors.spin(FORWARD, lift_motor_control, PERCENT)
        twiddler_mech.spin(FORWARD, twiddler_mech_control, PERCENT)
        grabber_motor.spin(FORWARD, grabber_motor_control, PERCENT)

        #if controller_1.buttonDown.pressing():
        #    lift_motors.spin_to_position(5,DEGREES,50,PERCENT) # going to 190 makes top pin seperate from the casing

        if bumper.pressing():
            global bumper_was_pressing
            if bumper_was_pressing == 0:
                bumper_was_pressing = 1
                print('Caleb2')

        if controller_1.buttonDown.pressing() and controller_1.buttonUp.pressing() and controller_1.buttonA.pressing():
            if reverse == 1:
                reverse = -1
            else:
                reverse = 1
        #if controller_1.buttonX.pressing():
        #    modslow = 0.5
        #if controller_1.buttonB.pressing():
        #    modslow = 1

        if controller_1.buttonLeft.pressing() and controller_1.buttonRight.pressing():
            new_auton_funct()

        #if controller_1.buttonA.pressing():
        #    lift_motors.spin_to_position(-162,DEGREES,50,PERCENT)
             # going to 190 makes top pin seperate from the casing
        if drive_left > drive_right:
            fastest = drive_left
        else:
            fastest = drive_right

        #
        #if grabber_distance_sensor.object_distance(MM) < 75 and grabber_dont_spin == False:
        #    if grabber_closed == False:
        #        grabber_motor.spin(FORWARD, -100,PERCENT)
        #        sleep (10,MSEC)
        #        if grabber_motor.torque() > 0.5:
        #            grabber_closed = True
        #    else:
        #            grabber_motor.stop()
        #            grabber_closed = False
        #            grabber_dont_spin = True

            
        #if grabber_dont_spin == True:
        #    if grabber_distance_sensor.object_distance(MM) > 75:
        #        grabber_dont_spin = False

        #if controller_1.buttonA.pressing():
        #    color_value = twiddler_color_sensor.hue()

        if controller_1.buttonB.pressing():
            preset = lift_motors.position(DEGREES)

        if controller_1.buttonA.pressing():
            run_to_preset = True

    

        if run_to_preset == True:
            if lift_motors.position() < preset - 4:
                lift_motors.spin(FORWARD, 50, PERCENT)
            elif lift_motors.position() > preset + 4:
                lift_motors.spin(REVERSE,50,PERCENT)
            else:
                lift_motors.stop()
                run_to_preset = False



        #if twiddler_running == True and (not twiddler_color_sensor.hue() < color_value + 6 and twiddler_color_sensor.hue() > color_value - 6):
        #    twiddler_mech.spin(FORWARD, -100, PERCENT)
        #    wait (150,MSEC)
        #    twiddler_mech.stop()
        #    wait(500,MSEC)
        #    twiddler_mech.stop()
    
        #twiddler_mech.spin(FORWARD, -100, PERCENT)
        #wait (150,MSEC)
        #twiddler_mech.stop()
        #wait(500,MSEC)
        #twiddler_mech.stop()


        
        #if controller_1.buttonB.pressing() and twiddler_button_released == True:
        #    if twiddler_running == False:
        #        twiddler_running = True
        #    else:
        #        twiddler_running = False
        #    twiddler_button_released = False
        #if not controller_1.buttonB.pressing():
       #     twiddler_button_released = True

        

        sleep(10,MSEC)

        print (color_value, twiddler_color_sensor.hue(), twiddler_running)



def user_control():
    brain.screen.clear_screen()
    brain.screen.print("driver control")
    # place driver control in this while loop
    drive_task()








controller_1.screen.clear_screen()
controller_1.screen.set_cursor(2,1)
controller_1.screen.print("Running")


while inertial_sensor.is_calibrating():
        controller_1.screen.set_cursor(2,1)

        controller_1.screen.print("Calibrating Gyro")
        wait(100, MSEC)
inertial_sensor.reset_rotation()
inertial_sensor.set_heading(0, DEGREES)

global keeprunning
keeprunning = True
def temp_detect():
    dark_red = Color(139, 0, 0)

    print("detecting temp")
    while True:
        if Motor.temperature(right_motor_b) > 50 or Motor.temperature(left_motor_b) > 50 or Motor.temperature(left_motor_a) > 50 or Motor.temperature(right_motor_a) > 50:
            while True:

                brain.screen.clear_screen(Color.ORANGE)
                brain.screen.set_pen_color(Color.GREEN)
        elif Motor.temperature(right_motor_b) > 55 or Motor.temperature(left_motor_b) > 55 or Motor.temperature(left_motor_a) > 55 or Motor.temperature(right_motor_a) > 55:
            brain.screen.clear_screen(Color.RED)
            brain.screen.set_pen_color(Color.GREEN)
        elif Motor.temperature(right_motor_b) > 60 or Motor.temperature(left_motor_b) > 60 or Motor.temperature(left_motor_a) > 60 or Motor.temperature(right_motor_a) > 60:
            brain.screen.set_fill_color(Color(139, 0, 0))
            brain.screen.draw_rectangle(0, 0, 480, 240)

#Thread(temp_detect)

comp = Competition(drive_task, new_auton_funct)
print('reading')
#twiddle(13)
#new_auton_funct()
#P_turn(relative_distance_angle(20),20)
#P_turn(relative_distance_angle(-3),20)

